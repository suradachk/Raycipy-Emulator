import os, shutil

src = 'D:/PROJECT/GAME/Raycipy-Emulator/RayCity/Raycity1.exe'
bak = 'D:/PROJECT/GAME/Raycipy-Emulator/RayCity/Raycity1.exe.orig'

if not os.path.exists(bak):
    shutil.copyfile(src, bak)
    print('Created Raycity1.exe.orig backup')

with open(src, 'rb') as f:
    exe = f.read()

s1_old = b'<requestedExecutionLevel level="requireAdministrator" uiAccess="false"></requestedExecutionLevel>'
s1_new = b'<requestedExecutionLevel level="asInvoker" uiAccess="false">' + b' ' * 11 + b'</requestedExecutionLevel>'

s2_old = b'            level="requireAdministrator"'
s2_new = b'            level="asInvoker"' + b' ' * 11

print(f's1_old len: {len(s1_old)}, s1_new len: {len(s1_new)}')
print(f's2_old len: {len(s2_old)}, s2_new len: {len(s2_new)}')
assert len(s1_old) == len(s1_new), 'length mismatch 1'
assert len(s2_old) == len(s2_new), 'length mismatch 2'
assert s1_old in exe, 's1_old not in exe'
assert s2_old in exe, 's2_old not in exe'

patched = exe.replace(s1_old, s1_new, 1).replace(s2_old, s2_new, 1)

with open(src, 'wb') as f:
    f.write(patched)

print('Patched Raycity1.exe successfully!')
