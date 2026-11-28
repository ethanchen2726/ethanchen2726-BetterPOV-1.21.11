"""Retarget the generated, fully patched BetterPOV 26.2 source to 26.3."""
from pathlib import Path

root = Path('source')


def update(path, replacements):
    file = root / path
    text = file.read_text()
    for old, new in replacements.items():
        if old not in text:
            raise SystemExit(f'{file}: missing expected 26.2 input {old!r}')
        text = text.replace(old, new)
    file.write_text(text)


for platform in ('fabric', 'paper'):
    (root / platform / f'{platform}-26.2').rename(root / platform / f'{platform}-26.3')

update('settings.gradle.kts', {'26.2': '26.3'})
update('gradle.properties', {'version=1.4.0': 'version=1.5.0'})
update('gradle/wrapper/gradle-wrapper.properties', {'9.5.1': '9.6.0'})
for module in ('fabric-core', 'fabric-26.3'):
    update(f'fabric/{module}/gradle.properties', {
        'minecraft_version=26.2': 'minecraft_version=26.3',
        'loader_version=0.19.5': 'loader_version=0.20.1',
        '0.154.0+26.2': '0.166.0+26.3',
        '26.2.155': '26.3.161',
        'modmenu_version=20.0.2': 'modmenu_version=21.0.1',
    })
update('fabric/build.gradle.kts', {'1.17-SNAPSHOT': '1.17.21'})
update('fabric/fabric-core/build.gradle.kts', {'1.17-SNAPSHOT': '1.17.21'})
for module in ('paper-core', 'paper-26.3'):
    update(f'paper/{module}/gradle.properties', {'26.2.build.+': '26.3.build.263-stable'})
update('paper/paper-core/build.gradle.kts', {'minecraftVersion("26.2")': 'minecraftVersion("26.3")'})
update('paper/paper-core/src/main/resources/paper-plugin.yml', {'26.2': '26.3'})
update('fabric/fabric-core/src/main/resources/fabric.mod.json', {'26.2': '26.3', '>=0.19.3': '>=0.20.1'})
