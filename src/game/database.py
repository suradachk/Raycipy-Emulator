from __future__ import annotations
import json
import logging
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

logger = logging.getLogger("Database")

DEFAULT_RP = 100
DEFAULT_COMBO = 0
DEFAULT_MAX_SP = 0
DEFAULT_UNKNOWN_VALUE = 0
DEFAULT_INVENTORY_SLOTS = 30
DEFAULT_TRUNK_SLOTS = 9
DEFAULT_CAR_FUEL = 100
DEFAULT_ITEM_EXPIRE_TIME = 73051


@dataclass
class Car:
    car_id: int
    model_id: int
    name: str
    level: int = 200
    unk: int = 0
    endurance: int = 1000
    max_endurance: int = 1000
    exp: int = 0
    fuel: int = DEFAULT_CAR_FUEL
    max_fuel: int = DEFAULT_CAR_FUEL
    mileage: int = 0


@dataclass
class InventoryItem:
    slot: int
    item_id: int
    count: int = 1
    expire_time: int = DEFAULT_ITEM_EXPIRE_TIME
    owner_id: int = 0


@dataclass
class Character:
    char_id: int
    account_id: int
    name: str
    gender: int = 0
    combo: int = DEFAULT_COMBO
    unk_value: int = DEFAULT_UNKNOWN_VALUE
    level: int = 60
    exp: int = 0
    money: int = 2147483647
    mileage: int = 0
    town_id: int = 4097
    rp: int = DEFAULT_RP
    max_sp: int = DEFAULT_MAX_SP
    inventory_slots: int = DEFAULT_INVENTORY_SLOTS
    cars: list[Car] = field(default_factory=list)
    inventory: list[InventoryItem] = field(default_factory=list)
    selected_car_id: int = 0
    last_x: float = 0.0
    last_y: float = 0.0
    last_z: float = 0.0
    last_heading: float = 0.0

    def add_default_car(self):
        car = Car(car_id=1, model_id=2001, name="Escarabajo")
        self.cars.append(car)
        self.selected_car_id = car.car_id


@dataclass
class Account:
    account_id: int
    username: str
    password: str
    characters: list[Character] = field(default_factory=list)
    selected_char_id: int = 0


class Database:
    def __init__(self):
        self._accounts: dict[str, Account] = {}
        self._account_by_id: dict[int, Account] = {}
        self._char_by_id: dict[int, Character] = {}
        self._next_account_id = 1
        self._next_char_id = 1
        self._next_car_id = 100

        default_path = Path(__file__).resolve().parents[2] / "data" / "Raycity_db.json"
        self._path = Path(os.environ.get("RAYCITY_DB_PATH", default_path))
        self._mtime_ns = 0

        self._engine = os.environ.get("RAYCITY_DB_ENGINE", "auto").strip().lower()
        self._mysql_conn = None
        self._using_mysql = False

        if self._engine in ("auto", "mysql"):
            self._using_mysql = self._try_init_mysql()

        if self._using_mysql:
            logger.info("Using MySQL database backend (Docker / Remote)")
            self._load_from_mysql()
        else:
            logger.info("Using local JSON file database backend (%s)", self._path)
            if not self._load_from_json():
                self._create_account("test", "test123", persist=False)
                self.save()
            elif "test" not in self._accounts:
                self._create_account("test", "test123", persist=False)
                self.save()

    # ─── MySQL Backend ────────────────────────────────────────────────────────

    def _get_mysql_connection(self):
        if self._mysql_conn:
            try:
                self._mysql_conn.ping(reconnect=True)
                return self._mysql_conn
            except Exception:
                self._mysql_conn = None

        import pymysql

        host = os.environ.get("RAYCITY_DB_HOST", "127.0.0.1").strip()
        port = int(os.environ.get("RAYCITY_DB_PORT", "3306"))
        user = os.environ.get("RAYCITY_DB_USER", "raycity").strip()
        password = os.environ.get("RAYCITY_DB_PASSWORD", "raycity123").strip()
        database = os.environ.get("RAYCITY_DB_NAME", "raycity_db").strip()

        self._mysql_conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database,
            charset="utf8mb4",
            autocommit=True,
        )
        return self._mysql_conn

    def _try_init_mysql(self) -> bool:
        try:
            conn = self._get_mysql_connection()
            with conn.cursor() as cur:
                cur.execute("""
                CREATE TABLE IF NOT EXISTS `accounts` (
                    `account_id` INT NOT NULL AUTO_INCREMENT,
                    `username` VARCHAR(64) NOT NULL UNIQUE,
                    `password` VARCHAR(64) NOT NULL,
                    `selected_char_id` INT NOT NULL DEFAULT 0,
                    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    PRIMARY KEY (`account_id`)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
                """)
                cur.execute("""
                CREATE TABLE IF NOT EXISTS `characters` (
                    `char_id` INT NOT NULL AUTO_INCREMENT,
                    `account_id` INT NOT NULL,
                    `name` VARCHAR(64) NOT NULL UNIQUE,
                    `gender` INT NOT NULL DEFAULT 0,
                    `combo` INT NOT NULL DEFAULT 0,
                    `unk_value` INT NOT NULL DEFAULT 0,
                    `level` INT NOT NULL DEFAULT 60,
                    `exp` INT NOT NULL DEFAULT 0,
                    `money` BIGINT NOT NULL DEFAULT 2147483647,
                    `mileage` INT NOT NULL DEFAULT 0,
                    `town_id` INT NOT NULL DEFAULT 4097,
                    `rp` INT NOT NULL DEFAULT 100,
                    `max_sp` INT NOT NULL DEFAULT 0,
                    `inventory_slots` INT NOT NULL DEFAULT 30,
                    `selected_car_id` INT NOT NULL DEFAULT 0,
                    `last_x` FLOAT NOT NULL DEFAULT 0.0,
                    `last_y` FLOAT NOT NULL DEFAULT 0.0,
                    `last_z` FLOAT NOT NULL DEFAULT 0.0,
                    `last_heading` FLOAT NOT NULL DEFAULT 0.0,
                    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    PRIMARY KEY (`char_id`),
                    CONSTRAINT `fk_characters_account` FOREIGN KEY (`account_id`) REFERENCES `accounts` (`account_id`) ON DELETE CASCADE
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
                """)
                cur.execute("""
                CREATE TABLE IF NOT EXISTS `cars` (
                    `car_id` INT NOT NULL AUTO_INCREMENT,
                    `char_id` INT NOT NULL,
                    `model_id` INT NOT NULL DEFAULT 29,
                    `name` VARCHAR(64) NOT NULL DEFAULT '무르시엘라고',
                    `level` INT NOT NULL DEFAULT 200,
                    `unk` INT NOT NULL DEFAULT 0,
                    `endurance` INT NOT NULL DEFAULT 1000,
                    `max_endurance` INT NOT NULL DEFAULT 1000,
                    `exp` INT NOT NULL DEFAULT 0,
                    `fuel` INT NOT NULL DEFAULT 100,
                    `max_fuel` INT NOT NULL DEFAULT 100,
                    `mileage` INT NOT NULL DEFAULT 0,
                    PRIMARY KEY (`car_id`),
                    CONSTRAINT `fk_cars_character` FOREIGN KEY (`char_id`) REFERENCES `characters` (`char_id`) ON DELETE CASCADE
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
                """)
                cur.execute("""
                CREATE TABLE IF NOT EXISTS `inventory_items` (
                    `id` INT NOT NULL AUTO_INCREMENT,
                    `char_id` INT NOT NULL,
                    `owner_id` INT NOT NULL DEFAULT 0,
                    `slot` INT NOT NULL DEFAULT 0,
                    `item_id` INT NOT NULL,
                    `count` INT NOT NULL DEFAULT 1,
                    `expire_time` INT NOT NULL DEFAULT 73051,
                    PRIMARY KEY (`id`),
                    KEY `idx_char_slot` (`char_id`, `slot`),
                    CONSTRAINT `fk_inventory_character` FOREIGN KEY (`char_id`) REFERENCES `characters` (`char_id`) ON DELETE CASCADE
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
                """)
            return True
        except Exception as e:
            if self._engine == "mysql":
                logger.error("MySQL connection failed: %s", e)
                raise
            logger.info("MySQL connection unavailable (%s), falling back to JSON", e)
            return False

    def _load_from_mysql(self) -> bool:
        try:
            conn = self._get_mysql_connection()
            self._accounts.clear()
            self._account_by_id.clear()
            self._char_by_id.clear()

            with conn.cursor() as cur:
                cur.execute("SELECT account_id, username, password, selected_char_id FROM accounts")
                acc_rows = cur.fetchall()
                for row in acc_rows:
                    acc = Account(
                        account_id=row[0],
                        username=row[1],
                        password=row[2],
                        selected_char_id=row[3],
                    )
                    self._accounts[acc.username.lower()] = acc
                    self._account_by_id[acc.account_id] = acc

                cur.execute("""
                    SELECT char_id, account_id, name, gender, combo, unk_value,
                           level, exp, money, mileage, town_id, rp, max_sp,
                           inventory_slots, selected_car_id, last_x, last_y, last_z, last_heading
                    FROM characters
                """)
                char_rows = cur.fetchall()
                for row in char_rows:
                    char = Character(
                        char_id=row[0],
                        account_id=row[1],
                        name=row[2],
                        gender=row[3],
                        combo=row[4],
                        unk_value=row[5],
                        level=row[6],
                        exp=row[7],
                        money=row[8],
                        mileage=row[9],
                        town_id=row[10],
                        rp=row[11],
                        max_sp=row[12],
                        inventory_slots=row[13],
                        selected_car_id=row[14],
                        last_x=row[15],
                        last_y=row[16],
                        last_z=row[17],
                        last_heading=row[18],
                    )
                    self._char_by_id[char.char_id] = char
                    acc = self._account_by_id.get(char.account_id)
                    if acc:
                        acc.characters.append(char)

                cur.execute("""
                    SELECT car_id, char_id, model_id, name, level, unk, endurance,
                           max_endurance, exp, fuel, max_fuel, mileage
                    FROM cars
                """)
                car_rows = cur.fetchall()
                for row in car_rows:
                    car = Car(
                        car_id=row[0],
                        model_id=row[2],
                        name=row[3],
                        level=row[4],
                        unk=row[5],
                        endurance=row[6],
                        max_endurance=row[7],
                        exp=row[8],
                        fuel=row[9],
                        max_fuel=row[10],
                        mileage=row[11],
                    )
                    char = self._char_by_id.get(row[1])
                    if char:
                        char.cars.append(car)

                cur.execute("""
                    SELECT char_id, owner_id, slot, item_id, count, expire_time
                    FROM inventory_items
                """)
                inv_rows = cur.fetchall()
                for row in inv_rows:
                    item = InventoryItem(
                        slot=row[2],
                        item_id=row[3],
                        count=row[4],
                        expire_time=row[5],
                        owner_id=row[1],
                    )
                    char = self._char_by_id.get(row[0])
                    if char:
                        char.inventory.append(item)

            # If MySQL database is completely empty, try importing from JSON or create default
            if not self._accounts:
                if self._path.exists():
                    logger.info("MySQL is empty, migrating existing JSON data into MySQL...")
                    self._load_from_json()
                    self._save_to_mysql()
                else:
                    self._create_account("test", "test123", persist=True)

            self._next_account_id = max(self._account_by_id.keys(), default=0) + 1
            self._next_char_id = max(self._char_by_id.keys(), default=0) + 1
            max_car_id = 0
            for char in self._char_by_id.values():
                for car in char.cars:
                    max_car_id = max(max_car_id, car.car_id)
            self._next_car_id = max(100, max_car_id + 1)
            self._ensure_defaults()
            return True
        except Exception as e:
            logger.exception("Failed to load data from MySQL: %s", e)
            return False

    def _save_to_mysql(self):
        try:
            conn = self._get_mysql_connection()
            with conn.cursor() as cur:
                for acc in list(self._account_by_id.values()):
                    cur.execute("""
                        INSERT INTO accounts (account_id, username, password, selected_char_id)
                        VALUES (%s, %s, %s, %s)
                        ON DUPLICATE KEY UPDATE
                            password = VALUES(password),
                            selected_char_id = VALUES(selected_char_id)
                    """, (acc.account_id, acc.username, acc.password, acc.selected_char_id))

                for char in list(self._char_by_id.values()):
                    cur.execute("""
                        INSERT INTO characters (
                            char_id, account_id, name, gender, combo, unk_value,
                            level, exp, money, mileage, town_id, rp, max_sp,
                            inventory_slots, selected_car_id, last_x, last_y, last_z, last_heading
                        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                        ON DUPLICATE KEY UPDATE
                            combo = VALUES(combo),
                            unk_value = VALUES(unk_value),
                            level = VALUES(level),
                            exp = VALUES(exp),
                            money = VALUES(money),
                            mileage = VALUES(mileage),
                            town_id = VALUES(town_id),
                            rp = VALUES(rp),
                            max_sp = VALUES(max_sp),
                            inventory_slots = VALUES(inventory_slots),
                            selected_car_id = VALUES(selected_car_id),
                            last_x = VALUES(last_x),
                            last_y = VALUES(last_y),
                            last_z = VALUES(last_z),
                            last_heading = VALUES(last_heading)
                    """, (
                        char.char_id, char.account_id, char.name, char.gender, char.combo, char.unk_value,
                        char.level, char.exp, char.money, char.mileage, char.town_id, char.rp, char.max_sp,
                        char.inventory_slots, char.selected_car_id, char.last_x, char.last_y, char.last_z, char.last_heading
                    ))

                    for car in char.cars:
                        cur.execute("""
                            INSERT INTO cars (
                                car_id, char_id, model_id, name, level, unk,
                                endurance, max_endurance, exp, fuel, max_fuel, mileage
                            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                            ON DUPLICATE KEY UPDATE
                                level = VALUES(level),
                                endurance = VALUES(endurance),
                                max_endurance = VALUES(max_endurance),
                                exp = VALUES(exp),
                                fuel = VALUES(fuel),
                                max_fuel = VALUES(max_fuel),
                                mileage = VALUES(mileage)
                        """, (
                            car.car_id, char.char_id, car.model_id, car.name, car.level, car.unk,
                            car.endurance, car.max_endurance, car.exp, car.fuel, car.max_fuel, car.mileage
                        ))

                    # Sync inventory items atomically per character
                    cur.execute("DELETE FROM inventory_items WHERE char_id = %s", (char.char_id,))
                    if char.inventory:
                        cur.executemany("""
                            INSERT INTO inventory_items (char_id, owner_id, slot, item_id, count, expire_time)
                            VALUES (%s, %s, %s, %s, %s, %s)
                        """, [
                            (char.char_id, item.owner_id or char.char_id, item.slot, item.item_id, item.count, item.expire_time)
                            for item in char.inventory
                        ])
            conn.commit()
        except Exception as e:
            logger.exception("Failed to save data to MySQL: %s", e)

    def _mysql_delete_character(self, char_id: int):
        try:
            conn = self._get_mysql_connection()
            with conn.cursor() as cur:
                cur.execute("DELETE FROM characters WHERE char_id = %s", (char_id,))
            conn.commit()
        except Exception as e:
            logger.exception("Failed to delete character %d from MySQL: %s", char_id, e)

    # ─── Accounts ─────────────────────────────────────────────────────────────

    def _create_account(self, username: str, password: str, persist: bool = True) -> Account:
        acc = Account(
            account_id=self._next_account_id,
            username=username,
            password=password,
        )
        self._next_account_id += 1
        self._accounts[username.lower()] = acc
        self._account_by_id[acc.account_id] = acc
        if persist:
            self.save()
        return acc

    def authenticate(self, username: str, password: str) -> Optional[Account]:
        self.reload_if_changed()
        acc = self._accounts.get(username.lower())
        if acc:
            if acc.password != password:
                acc.password = password
                self.save()
            return acc
        acc = self._create_account(username, password)
        return acc

    def get_account(self, account_id: int) -> Optional[Account]:
        self.reload_if_changed()
        return self._account_by_id.get(account_id)

    def next_char_id_hint(self) -> int:
        return self._next_char_id

    # ─── Characters ───────────────────────────────────────────────────────────

    def check_name_exists(self, name: str) -> bool:
        self.reload_if_changed()
        return any(c.name.lower() == name.lower() for c in self._char_by_id.values())

    def create_character(self, account: Account, name: str, gender: int,
                         combo: int, unk_value: int) -> Character:
        self.reload_if_changed()
        account = self._account_by_id.get(account.account_id, account)
        char = Character(
            char_id=self._next_char_id,
            account_id=account.account_id,
            name=name,
            gender=gender,
            combo=combo,
            unk_value=unk_value,
        )
        char.add_default_car()
        char.cars[-1].car_id = self._next_car_id
        char.selected_car_id = self._next_car_id
        self._next_car_id += 1
        self._next_char_id += 1
        account.characters.append(char)
        self._char_by_id[char.char_id] = char
        self.save()
        return char

    def delete_character(self, account: Account, char_id: int) -> bool:
        self.reload_if_changed()
        account = self._account_by_id.get(account.account_id, account)
        char = self._char_by_id.get(char_id)
        if char and char.account_id == account.account_id:
            account.characters = [c for c in account.characters if c.char_id != char_id]
            if account.selected_char_id == char_id:
                account.selected_char_id = account.characters[-1].char_id if account.characters else 0
            del self._char_by_id[char_id]
            if self._using_mysql:
                self._mysql_delete_character(char_id)
            self.save()
            return True
        return False

    def get_character(self, char_id: int) -> Optional[Character]:
        self.reload_if_changed()
        return self._char_by_id.get(char_id)

    def buy_car(self, char: Character, model_id: int, name: str, price: int) -> Optional[Car]:
        if char.money < price:
            return None
        car = Car(car_id=self._next_car_id, model_id=model_id, name=name, level=1)
        self._next_car_id += 1
        char.money -= price
        char.cars.append(car)
        self.save()
        return car

    def latest_character(self) -> Optional[Character]:
        self.reload_if_changed()
        for account in self._account_by_id.values():
            if account.selected_char_id:
                char = self.get_character(account.selected_char_id)
                if char:
                    return char
            if account.characters:
                return account.characters[-1]
        return None

    def save(self):
        if self._using_mysql:
            self._save_to_mysql()
        self._save_to_json()

    def _save_to_json(self):
        self._path.parent.mkdir(parents=True, exist_ok=True)
        data = {
            "next_account_id": self._next_account_id,
            "next_char_id": self._next_char_id,
            "next_car_id": self._next_car_id,
            "accounts": [self._account_to_dict(acc) for acc in self._account_by_id.values()],
        }
        self._path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        self._remember_mtime()

    def reload_if_changed(self) -> bool:
        if self._using_mysql:
            return False
        try:
            mtime_ns = self._path.stat().st_mtime_ns
        except OSError:
            return False
        if self._mtime_ns and mtime_ns == self._mtime_ns:
            return False
        return self._load_from_json()

    def _load_from_json(self) -> bool:
        if not self._path.exists():
            return False
        try:
            data = json.loads(self._path.read_text(encoding="utf-8"))
            needs_upgrade = self._data_needs_upgrade(data)
            accounts = data.get("accounts", [])
            self._accounts.clear()
            self._account_by_id.clear()
            self._char_by_id.clear()
            for raw_acc in accounts:
                acc = self._account_from_dict(raw_acc)
                self._accounts[acc.username.lower()] = acc
                self._account_by_id[acc.account_id] = acc
                for char in acc.characters:
                    self._char_by_id[char.char_id] = char
            self._next_account_id = max(
                int(data.get("next_account_id", 1)),
                max(self._account_by_id.keys(), default=0) + 1,
            )
            self._next_char_id = max(
                int(data.get("next_char_id", 1)),
                max(self._char_by_id.keys(), default=0) + 1,
            )
            max_car_id = 0
            for acc in self._account_by_id.values():
                for char in acc.characters:
                    for car in char.cars:
                        max_car_id = max(max_car_id, car.car_id)
            self._next_car_id = max(int(data.get("next_car_id", 100)), max_car_id + 1, 100)
            if self._ensure_defaults() or needs_upgrade:
                self.save()
            else:
                self._remember_mtime()
            return True
        except Exception:
            self._accounts.clear()
            self._account_by_id.clear()
            self._char_by_id.clear()
            self._next_account_id = 1
            self._next_char_id = 1
            self._next_car_id = 100
            return False

    def _remember_mtime(self) -> None:
        try:
            self._mtime_ns = self._path.stat().st_mtime_ns
        except OSError:
            self._mtime_ns = 0

    def _account_to_dict(self, acc: Account) -> dict:
        return {
            "account_id": acc.account_id,
            "username": acc.username,
            "password": acc.password,
            "selected_char_id": acc.selected_char_id,
            "characters": [self._character_to_dict(char) for char in acc.characters],
        }

    def _character_to_dict(self, char: Character) -> dict:
        return {
            "char_id": char.char_id,
            "account_id": char.account_id,
            "name": char.name,
            "gender": char.gender,
            "combo": char.combo,
            "unk_value": char.unk_value,
            "level": char.level,
            "exp": char.exp,
            "money": char.money,
            "mileage": char.mileage,
            "town_id": char.town_id,
            "rp": char.rp,
            "max_sp": char.max_sp,
            "inventory_slots": char.inventory_slots,
            "selected_car_id": char.selected_car_id,
            "last_x": char.last_x,
            "last_y": char.last_y,
            "last_z": char.last_z,
            "last_heading": char.last_heading,
            "cars": [car.__dict__.copy() for car in char.cars],
            "inventory": [self._inventory_item_to_dict(item) for item in char.inventory],
        }

    def _inventory_item_to_dict(self, item: InventoryItem) -> dict:
        return item.__dict__.copy()

    def _account_from_dict(self, data: dict) -> Account:
        acc = Account(
            account_id=int(data.get("account_id", 0)),
            username=str(data.get("username", "")),
            password=str(data.get("password", "")),
            selected_char_id=int(data.get("selected_char_id", 0)),
        )
        acc.characters = [self._character_from_dict(raw) for raw in data.get("characters", [])]
        return acc

    def _character_from_dict(self, data: dict) -> Character:
        char = Character(
            char_id=int(data.get("char_id", 0)),
            account_id=int(data.get("account_id", 0)),
            name=str(data.get("name", "")),
            gender=int(data.get("gender", 0)),
            combo=int(data.get("combo", DEFAULT_COMBO)),
            unk_value=int(data.get("unk_value", DEFAULT_UNKNOWN_VALUE)),
            level=int(data.get("level", 60)),
            exp=int(data.get("exp", 0)),
            money=int(data.get("money", 12345678)),
            mileage=int(data.get("mileage", 0)),
            town_id=int(data.get("town_id", 4097)),
            rp=int(data.get("rp", DEFAULT_RP)),
            max_sp=int(data.get("max_sp", DEFAULT_MAX_SP)),
            inventory_slots=int(data.get("inventory_slots", DEFAULT_INVENTORY_SLOTS)),
            selected_car_id=int(data.get("selected_car_id", 0)),
            last_x=float(data.get("last_x", 0.0)),
            last_y=float(data.get("last_y", 0.0)),
            last_z=float(data.get("last_z", 0.0)),
            last_heading=float(data.get("last_heading", 0.0)),
        )
        char.cars = [self._car_from_dict(raw) for raw in data.get("cars", [])]
        char.inventory = [self._inventory_item_from_dict(raw) for raw in data.get("inventory", [])]
        return char

    def _inventory_item_from_dict(self, data: dict) -> InventoryItem:
        return InventoryItem(
            slot=int(data.get("slot", 0)),
            item_id=int(data.get("item_id", 0)),
            count=int(data.get("count", 1)),
            expire_time=int(data.get("expire_time", DEFAULT_ITEM_EXPIRE_TIME)),
            owner_id=int(data.get("owner_id", 0)),
        )

    def _car_from_dict(self, data: dict) -> Car:
        return Car(
            car_id=int(data.get("car_id", 0)),
            model_id=int(data.get("model_id", 1)),
            name=str(data.get("name", "")),
            level=int(data.get("level", 1)),
            unk=int(data.get("unk", 0)),
            endurance=int(data.get("endurance", 1000)),
            max_endurance=int(data.get("max_endurance", 1000)),
            exp=int(data.get("exp", 0)),
            fuel=int(data.get("fuel", DEFAULT_CAR_FUEL)),
            max_fuel=int(data.get("max_fuel", DEFAULT_CAR_FUEL)),
            mileage=int(data.get("mileage", 0)),
        )

    def _data_needs_upgrade(self, data: dict) -> bool:
        for raw_acc in data.get("accounts", []):
            for raw_char in raw_acc.get("characters", []):
                for key in (
                    "combo",
                    "unk_value",
                    "rp",
                    "max_sp",
                    "inventory_slots",
                    "last_x",
                    "last_y",
                    "last_z",
                    "last_heading",
                ):
                    if key not in raw_char:
                        return True
                for raw_item in raw_char.get("inventory", []):
                    if "expire_time" not in raw_item:
                        return True
                    if "owner_id" not in raw_item:
                        return True
                for raw_car in raw_char.get("cars", []):
                    for key in ("fuel", "max_fuel", "mileage"):
                        if key not in raw_car:
                            return True
        return False

    def _ensure_defaults(self) -> bool:
        changed = False
        for char in self._char_by_id.values():
            if int(getattr(char, "rp", 0) or 0) <= 0:
                char.rp = DEFAULT_RP
                changed = True
            if int(getattr(char, "inventory_slots", 0) or 0) <= 0:
                char.inventory_slots = DEFAULT_INVENTORY_SLOTS
                changed = True
            for attr in ("last_x", "last_y", "last_z", "last_heading"):
                if not hasattr(char, attr):
                    setattr(char, attr, 0.0)
                    changed = True
            for item in char.inventory:
                if not getattr(item, "owner_id", 0):
                    item.owner_id = char.char_id
                    changed = True
                if int(getattr(item, "expire_time", 0) or 0) <= 0:
                    item.expire_time = DEFAULT_ITEM_EXPIRE_TIME
                    changed = True
            for car in char.cars:
                if int(getattr(car, "fuel", 0) or 0) <= 0:
                    car.fuel = DEFAULT_CAR_FUEL
                    changed = True
                if int(getattr(car, "max_fuel", 0) or 0) <= 0:
                    car.max_fuel = DEFAULT_CAR_FUEL
                    changed = True
                if car.max_fuel < car.fuel:
                    car.max_fuel = car.fuel
                    changed = True
                if int(getattr(car, "mileage", 0) or 0) < 0:
                    car.mileage = 0
                    changed = True
        return changed

db = Database()
