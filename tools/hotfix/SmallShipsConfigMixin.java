package com.katzzotik.aeronauticshotairfix.mixin;

import net.neoforged.fml.event.config.ModConfigEvent;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Skip Small Ships' configuration parser after NeoForge has unloaded the file. */
@Mixin(targets = "com.talhanation.smallships.neoforge.common.CommonModBus", remap = false)
public abstract class SmallShipsConfigMixin {
    @Inject(method = "initRegisterConfigs", at = @At("HEAD"), cancellable = true, remap = false)
    private static void atelier$ignoreUnloading(ModConfigEvent event, CallbackInfo ci) {
        if (event instanceof ModConfigEvent.Unloading) ci.cancel();
    }
}
