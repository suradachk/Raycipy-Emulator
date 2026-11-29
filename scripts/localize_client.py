"""Apply English strings to the game's DataSub localization table."""

from collections import Counter
from pathlib import Path
import re
import struct
import zlib


ROOT = Path(__file__).resolve().parents[1]
TABLE = ROOT / "RayCity/DataSub/data09.0m"
CAR_TABLE = TABLE.with_name("data18.0m")
CAR_CLASSES = {
    1: "Compact",
    2: "Small Mid-size",
    3: "Mid-size",
    4: "Full-size",
    5: "Sports",
    6: "Supercar",
    8: "Concept",
    9: "Legend",
}
BASE_TRANSLATIONS = {
    # Original keys
    "stAppExcuteFailed": "Game execution failed.",
    "stAppExcuteFailed2": "Game execution failed. Please reinstall the game.",
    "wrGameTitle": "Raycity",
    "wrError": "Error",
    "stDetectWhatAnswer": "An unauthorized program was detected (%S). Terminate it?",
    "stRestartGamePlease": "The program has been terminated. Please restart the game.",
    "stDestroyAndRestart": "The program could not be terminated. Please close it and restart.",
    "stDestroyAndRestartPlease": "Please close the program and restart the game.",
    "stDestroyAndRestartPlease2": "An unauthorized program was detected (%S). Please close it and restart.",
    "stSeverDisconnectReTry": "Connection to the server has been lost. Please try again later.",
    "stLoadingDone": "Loading complete.",
    "stLoadingResource": "Loading resources...",
    "stLoginAgainPlease": "Authentication failed. Please log in again.",
    "stLogInFailed": "Login failed.",
    "stAlreadyLogin": "This account is already logged in. Existing session terminated, please log in again.",
    "stUserInformationNotMatch": "User information does not match.",
    "stPcBangUseOnly": "This server is only available in PC Bang.",
    "stAdultUseOnly": "Only users 18 and older may connect.",
    "stCanNotConnectServer": "Cannot connect to server.",
    "stGoToProfileStage": "Entering character select screen...",
    "wrID": "Account",
    "wrPassword2": "Password",
    "wrLogIn": "Login",
    "wrComplex": "Busy",
    "wrNormal": "Normal",
    "wrSmooth": "Smooth",
    "wrButtonRefresh": "Refresh",
    "wrButtonConnect": "Connect",
    "wrButtonFinish": "Exit",
    "wrSeverList": "Server List",
    "wrChannelList": "Channel List",
    "stConnectingToServer": "Connecting to server...",
    "stDisconnectFromServer": "Disconnected from server.",
    "stOptionInit": "Reset Options",
    "stResetOption": "Reset game options to default.",
    "stSetLowOption": "Set game options to low settings.",
    "stImageDownloading": "Downloading image assets...",
    "stNewsDownloading": "Downloading news...",
    "stIncorrectVirsionTryPatch": "Version mismatch. Please update client.",
    "stPlzRunAfterPatcher": "Can't run 'Raycity.exe' without 'Patcher.exe'. Please run 'Patcher.exe' first.",
    "wrCredits": "Credits",

    "wdNProtect": "nProtect GameGuard",
    "stNProtectNPGAMEMON_ERROR_EXIST": "GameGuard is currently running. Please try again later.",
    "stNProtectNPGAMEMON_ERROR_GAME_EXIST": "Game is already running. Please close it and try again.",
    "stNProtectNPGAMEMON_ERROR_INIT": "GameGuard initialization error. Please close conflicting programs or reboot.",
    "stNProtectNPGAMEMON_ERROR_AUTH_GAMEGUARD": "GameGuard files are missing or corrupted. Please run setup.",
    "stNProtectNPGAMEMON_ERROR_CRYPTOAPI": "Windows CryptoAPI system files are corrupted. Please reinstall IE.",
    "stNProtectNPGAMEMON_ERROR_EXECUTE": "Failed to run GameGuard. Please run setup.",
    "stNProtectNPGAMEMON_ERROR_ILLEGAL_PRG": "Illegal program detected. Please close it before running the game.",
    "stNProtectNPGMUP_ERROR_ABORT": "GameGuard update was aborted. Please check network and firewall settings.",
    "stNProtectNPGMUP_ERROR_CONNECT": "GameGuard update failed. Please check network connection and firewall.",
    "stNProtectNPGMUP_ERROR_AUTH": "GameGuard update not complete. Please pause antivirus or PC manager.",
    "stNProtectNPGAMEMON_ERROR_NPSCAN": "Security scan module failed to load. Insufficient memory or virus infection.",
    "stNProtectInitErrorDefault": "GameGuard initialization error. Send *.erl from GameGuard folder to Game2@inca.co.kr.",
    "stNProtectMsgBoxCaption": "Anti-Cheat Error:",
    "stNProtectNPGAMEMON_INIT_ERROR": "Anti-Cheat init error: %lu",
    "stNProtectNPGAMEMON_SPEEDHACK": "Speed hack detected.",
    "stNProtectNPGAMEMON_GAMEHACK_KILLED": "Cheat program detected and terminated.",
    "stNProtectNPGAMEMON_GAMEHACK_DETECT": "Cheat program detected.",
    "stNProtectNPGAMEMON_GAMEHACK_DOUBT": "Game client or security module has been modified.",

    "stLoginGameStateRUN": "Active",
    "stLoginGameStateZT": "Siege",
    "wrTimeEnvironment1": "Noon",
    "wrTimeEnvironment2": "Evening",
    "wrTimeEnvironment3": "Night",
    "wrTimeEnvironment4": "Dawn",
    "stTimeEnvironmentTimeLeft": "(Until %s: %d min left)",

    # Additional UI keys referenced by Raycity1.exe
    "stChannelMessage": "Welcome to RayCity Server!",
    "wrBack": "Back",
    "wrVerifyFiles": "Verify Files",
    "stVerifyFile": "Verifying files...",
    "stVerifyFileSucceed": "Files verified successfully.",
    "stVerifyFileFailed": "File verification failed.",
    "wrUseSingleCore": "Single Core",
    "wrUseSingleCoreTooltip": "Run game on a single CPU core for compatibility.",
    "wrFindPwd": "Find Password",
    "wrFindPwd1": "Find Password",
    "stNeedPassTutorial": "Tutorial required.",
    "stProfileCreateFailed": "Failed to create character.",
    "stProfileCreateDone": "Character created successfully.",
    "stAlreadyProfileName": "Character name already in use.",
    "stAlreadyProfileNameBefore": "Character name already exists.",
    "stRenameCharNameFailed": "Failed to rename character.",
    "stRenameCharNameSuccess": "Character renamed successfully.",
    "stProfileDelDone": "Character deleted successfully.",
    "stProfileDelFailed": "Failed to delete character.",
    "stProfileDelFailedGuildMaster": "Guild masters cannot delete their character.",
    "wrProfile": "Character",
    "wrCreateProfile": "Create Character",
    "wrGameStart2": "Start Game",
    "stCreatingProfile": "Creating character...",
    "stDeletingProfile": "Deleting character...",
    "stInvalidNickName2": "Invalid character name.",
    "stSelectCar": "Select Car",
    "stProfileNameChecking": "Checking character name...",
    "stNameIsTooLong": "Character name is too long.",
    "stNameIsTooShort": "Character name is too short.",
    "stNoMoreProfile": "No more character slots available.",
    "stNeedProfileToStart": "Please select a character to start.",
    "stFirstCarDressRandom": "Random",
    "stFirstCarDressRandomTooltip": "Randomize outfit",
    "stChooseFirstCarDress": "Choose Outfit",
    "stChooseFirstCarPaint": "Choose Paint",
    "stChooseFirstCarExteriorSet": "Choose Exterior",
    "stFirstCarNoDecal": "No Decal",
    "stFirstCarNoWheel": "Default Wheels",
    "stFirstCarNoPlate": "Default Plate",
    "stFirstCarNoGlass": "Default Glass",
    "stFirstCarNoLamp": "Default Lamps",
    "stRemainPeriodInDays": "%d days remaining",
    "stOnGame": "In Game",
    "stCanNotPCCar": "Cannot select this car.",
    "stCursedName": "This name contains prohibited words.",
    "stNotSupportWord": "Unsupported characters in name.",
    "stDecorateBackConfirm": "Cancel customization and return?",
    "stProfileDelAnswer2": "Are you sure you want to delete this character?",
    "stProfileDelAnswer2GuildMember": "Guild members must leave their guild before deleting character.",
    "stDelCharacterErrNotExceed3Hours": "Cannot delete character within 3 hours of creation.",
    "stDelCharacterErrAbnormalUser": "Account status abnormal, cannot delete character.",
    "stDealPwErrDelCharacter": "Incorrect transaction password.",
    "stRenameCharNameMsg": "Enter new character name:",
    "stCarDoorOpenOrCloseNotice3": "Doors toggled.",
    "stYouHaveRenameCharacterName": "You have a character rename pass available.",
    "stNotSelectedProvinceName": "Please select a region.",
    "stBuySuccess": "Purchase successful.",
    "stBuyFailed": "Purchase failed.",
    "stNotYetCashItem": "Item not yet available in cash shop.",
    "stCantGoFieldWithExpiredCar": "Cannot drive with an expired vehicle.",
    "wrRaynetLocationGarage": "Garage",
    "wrDone": "Done",
    "wrExit": "Exit",
    "wrProfileBack": "Back",
    "wrProfileCreateCancel": "Cancel",
    "wrControlPart": "Controls",
    "wrInventory": "Inventory",
    "wrInventory2": "Inventory",
    "wrOptionWindow": "Settings",
    "wrOptionDone": "Apply",
    "wrOptionQuestFavorite": "Favorite quests",
    "wrOptionQuick": "Quick settings",
    "wrOptionResetDefaults": "Reset to Defaults",
    "wrOptionSound": "Sound settings",
    "wrOptionTabEtc": "General",
    "wrOptionTabGraphic": "Graphics",
    "wrOptionTabQuick": "Quick Settings",
    "wrOptionTabRequest": "Requests",
    "wrOptionTabSound": "Audio",
    "wrSound": "Sound",
    "wrSoundVolume": "Volume",
    "wrBuy": "Buy",
    "wrBuy2": "Buy",
    "wrBuyAll": "Buy All",
    "wrBuyCar": "Buy Car",
    "wrBuyExpiredCar": "Buy Expired Car",
    "wrBuySome": "Buy Selected Items",
    "wrBuySomeDecal": "Buy Selected Decals",
    "wrBuySomePaint": "Buy Selected Paint",
    "wrBuySpecialItem": "Buy Special Item",
    "wrChangeChannel": "Change Channel",
    "wrEquip": "Equip",
    "wrFieldRacing": "Street Racing",
    "wrFieldSeoul": "Seoul",
    "wrGarage": "Garage",
    "wrItem": "Item",
    "wrItemBasic": "Basic Items",
    "wrMission": "Mission",
    "wrMissionComplete": "Mission Complete",
    "wrMissionGiveUp": "Abandon Mission",
    "wrMissionGiveUp2": "Abandon Mission",
    "wrQuickButton": "Shortcuts",
    "wrQuickSetting": "Quick Settings",
    "wrSell": "Sell",
    "wrSellAblePrice": "Sale Price",
    "wrSkill": "Skills",
    "wrSkillAcquirePoint": "Skill Points",
    "wrSkillImprovePoint": "Upgrade Points",
    "stCarSelectionTip": "Select a car.",
    "stCarDoorOpenOrCloseNotice": "Open or close the car doors.",
    "stEnterProfileName": "Enter a character name.",
    "stInvalidCharacterName": "Invalid character name.",
    "stInvalidCharacterName2": "Invalid character name.",
    "stEnterWrongPwdTooMany": "Too many incorrect password attempts.",
    "stLockedAccount": "This account is locked.",
    "stLoginAdminOnly": "This server is restricted to administrators.",
    "stLoginFailedGetCharacterList": "Could not load the character list.",
    "stLoginFailedInternal": "An internal error prevented login.",
    "stTooManyUser": "The server is full.",
    "wdBlockChangeWord": "**",
}

EXTRA = {
    "stCarNotYet": "This car is not available for sale.",
    "stGoCarShop": "Car Dealer",
    "stGoItemShop": "Item Shop",
    "stGoColorShop": "Paint Shop",
    "stGoLookShop": "Accessories",
    "stGoDressupShop": "Accessories",
    "stGoExteriorShop": "Exterior Shop",
    "stGoTunningShop": "Tuning Shop",
    "stGoGameShop": "General Store",
    "stGoPaintShop": "Paint Shop",
    "stCarShopTabRentacar": "Rental Cars",
    "stToShop": "Entering shop...",
    "stSelectCar": "Select a car.",
    "stTooltipCarShop": "Buy &#255 150 150 255&[cars]&#& here.",
    "stCarLevelAsc": "Car Level",
    "stCarLevelDesc": "Car Level",
    "wrCarLevel": "Car Level",
    "wrCarLevel1": "Car Level",
    "wrCarLevel2": "Car Level",
    "wrOwnedCarList": "Owned Cars",
    "wrRaynetLocationShop": "Shop",
    "wrCreateProfile": "Create Character",
    "wrDelProfile": "Delete Character",
    "wrGameStart": "Start Game",
    "wrGameStart2": "Play as This Character",
    "wrBack": "Back",
    "wrProfile": "Character Name",
    "stOnGame": "Connecting to game...",
    "stProfileNameChecking": "Checking character name...",
    "stProfileCreateDone": "Character created.",
    "stProfileCreateFailed": "Could not create the character.",
    "stProfileDelDone": "Character deleted.",
    "stProfileDelFailed": "Could not delete the character.",
    "stNeedProfileToStart": "Create a character before starting the game.",
}
FORMAT = re.compile(r"%[-+ #0]*(?:\d+|\*)?(?:\.(?:\d+|\*))?(?:I64|ll|[hlL])?[a-zA-Z%]")


def crypt(data, seed):
    key = struct.pack(
        "<16I",
        *(((seed ^ 0x8473FBC1) - i * 0x7B8C043F) & 0xFFFFFFFF for i in range(16)),
    )
    return bytes(byte ^ key[i % 64] for i, byte in enumerate(data))


def read_container(data):
    size, signature, flags, checksum, seed, raw_size = struct.unpack_from(
        "<IBBIII", data
    )
    if (size, signature, flags) != (len(data) - 4, 0x53, 3):
        raise ValueError("Unexpected DataSub container")
    payload = zlib.decompress(crypt(data[18:], seed))
    if (len(payload), zlib.adler32(payload, 0)) != (raw_size, checksum):
        raise ValueError("DataSub length or checksum mismatch")
    return payload, seed


def write_container(payload, seed):
    compressed = crypt(zlib.compress(payload, 9), seed)
    return struct.pack(
        "<IBBIII", len(compressed) + 14, 0x53, 3,
        zlib.adler32(payload, 0), seed, len(payload),
    ) + compressed


def read_string(payload, offset):
    length = struct.unpack_from("<I", payload, offset)[0] * 2
    start = offset + 4
    end = start + length
    if end > len(payload):
        raise ValueError("Truncated localization string")
    return payload[start:end].decode("utf-16le"), end


def encode_string(value):
    data = value.encode("utf-16le")
    return struct.pack("<I", len(data) // 2) + data


def rewrite_table(payload, translations):
    _, count = struct.unpack_from("<II", payload)
    offset = 8
    result = bytearray(payload[:offset])
    changed = 0
    for _ in range(count):
        start = offset
        key, offset = read_string(payload, offset)
        value_offset = offset
        value, offset = read_string(payload, offset)
        translation = translations.get(key, value)
        if translation != value and FORMAT.findall(translation) == FORMAT.findall(value):
            result.extend(payload[start:value_offset])
            result.extend(encode_string(translation))
            changed += 1
        else:
            result.extend(payload[start:offset])
    if offset != len(payload):
        raise ValueError("Unexpected trailing localization data")
    return bytes(result), changed


def rewrite_car_classes(payload):
    count = struct.unpack_from("<I", payload)[0]
    if count != 10:
        raise ValueError("Unexpected car class table")
    result = bytearray(payload[:4])
    offset = 4
    changed = 0
    for expected_id in range(count):
        class_id = payload[offset]
        if class_id != expected_id:
            raise ValueError("Unexpected car class ID")
        value, offset = read_string(payload, offset + 1)
        translation = CAR_CLASSES.get(class_id, value)
        result.append(class_id)
        result.extend(encode_string(translation))
        changed += translation != value
    result.extend(payload[offset:])
    return bytes(result), changed


def update_file(path, rewrite):
    original = path.read_bytes()
    payload, seed = read_container(original)
    translated, changed = rewrite(payload)
    if changed:
        replacement = write_container(translated, seed)
        if read_container(replacement) != (translated, seed):
            raise ValueError("English localization failed round-trip verification")
        backup = path.with_suffix(".0m.bak_orig")
        if not backup.exists():
            backup.write_bytes(original)
        temporary = path.with_suffix(".0m.tmp")
        temporary.write_bytes(replacement)
        temporary.replace(path)
    print(f"{path.name}: updated {changed} strings.")


def main():
    translations = BASE_TRANSLATIONS.copy()
    translations.update(EXTRA)
    update_file(TABLE, lambda payload: rewrite_table(payload, translations))
    update_file(CAR_TABLE, rewrite_car_classes)


if __name__ == "__main__":
    main()
