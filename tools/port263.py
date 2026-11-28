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

client = 'fabric/fabric-core/src/client/java/com/hpfxd/spectatorplus/fabric/client'
update(f'{client}/SpectatorKeybinds.java', {
    'import org.lwjgl.glfw.GLFW;': 'import com.mojang.blaze3d.platform.InputConstants;',
    'GLFW.GLFW_KEY_': 'InputConstants.KEY_',
})
update(f'{client}/mixin/EntityRendererMixin.java', {
    'Frustum;DDD)Z': 'Frustum;DDDF)Z',
    'double z, CallbackInfoReturnable': 'double z, float tickDelta, CallbackInfoReturnable',
})
update(f'{client}/mixin/LivingEntityMixin.java', {
    'import net.minecraft.world.phys.HitResult;':
        'import net.minecraft.world.phys.HitResult;\nimport net.minecraft.world.item.component.SwingAnimation;',
    'import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;':
        'import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;',
    'swing(Lnet/minecraft/world/InteractionHand;)V':
        'swing(Lnet/minecraft/world/InteractionHand;Lnet/minecraft/world/item/component/SwingAnimation;Z)Z',
    '@At("TAIL"))\n    private void spectatorplus$resetSpectatedAttackStrength(InteractionHand hand, CallbackInfo ci)':
        '@At("RETURN"))\n    private void spectatorplus$resetSpectatedAttackStrength(InteractionHand hand, SwingAnimation animation, boolean broadcast, CallbackInfoReturnable<Boolean> ci)',
    'if (!this.isBreakingBlock() && !this.isLookingAtBlock()) {':
        'if (ci.getReturnValueZ() && !this.isLookingAtBlock()) {',
    '    @Unique\n    private boolean isBreakingBlock() {\n        return ((LevelRendererAccessor) Minecraft.getInstance().levelRenderer).getDestroyingBlocks().containsKey(this.getId());\n    }\n\n': '',
})

# 26.3 separates equipped-item state from its renderer. Retain the spectator
# equip-state updates, but let the new renderer own arm and map submission.
hand = root / client / 'mixin/ItemInHandRendererMixin.java'
before, separator, _ = hand.read_text().partition('    @ModifyVariable(')
if not separator:
    raise SystemExit('Missing legacy hand rendering hooks')
before = before.replace('net.minecraft.client.renderer.ItemInHandRenderer',
                        'net.minecraft.client.player.FirstPersonHandsAndItems')
before = before.replace('@Mixin(ItemInHandRenderer.class)', '@Mixin(FirstPersonHandsAndItems.class)')
before = before.replace('    @Shadow @Final private Minecraft minecraft;\n', '')
before = before.replace('fixSpectatorHandHeight(CallbackInfo ci)', 'fixSpectatorHandHeight(LocalPlayer player, CallbackInfo ci)')
before = before.replace('SpecUtil.getCameraPlayer(this.minecraft)', 'SpecUtil.getCameraPlayer(Minecraft.getInstance())')
unused = {'AvatarRenderer', 'Entity', 'Player', 'PlayerModelPart', 'Final', 'ModifyVariable', 'Redirect'}
hand.write_text(''.join(line for line in before.splitlines(keepends=True)
                        if not (line.startswith('import ') and line.strip().rsplit('.', 1)[-1].rstrip(';') in unused)).rstrip() + '\n}\n')

# These sources were already disabled in 26.2's mixin config.
for name in ('ItemInHandRendererAccessor', 'GameRendererMixin'):
    (root / client / f'mixin/{name}.java').unlink()

widener = root / 'fabric/fabric-core/src/main/resources/spectatorplus.accesswidener'
widener.write_text(''.join(line for line in widener.read_text().splitlines(keepends=True)
                           if 'ItemInHandRenderer$HandRenderSelection' not in line
                           and 'Gui renderFood' not in line).rstrip() + '\n')
