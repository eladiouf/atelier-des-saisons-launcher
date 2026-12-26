package atelier.endgate;

import java.util.Arrays;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.Level;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.EntityTravelToDimensionEvent;
import dev.ftb.mods.ftbquests.quest.ServerQuestFile;

@Mod("atelier_end_gate")
public final class EndGate {
    // Blaze rods, Autumn, Arsenal, Wither. Stable IDs from build_ftb_quests.py.
    private static final long[] PREPARATION = {
        0x3CE07954C053E516L,
        0x0489A7C31C9FECB4L,
        0x6A81317B82A6B878L,
        0x02D2044E31BBAD94L
    };

    public EndGate() {
        NeoForge.EVENT_BUS.addListener(this::checkEndAccess);
    }

    private void checkEndAccess(EntityTravelToDimensionEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player)
                || !Level.END.equals(event.getDimension())
                || Level.END.equals(player.level().dimension())) {
            return;
        }

        boolean prepared = ServerQuestFile.getInstance()
                .flatMap(file -> file.getTeamData(player))
                .map(team -> Arrays.stream(PREPARATION)
                        .allMatch(id -> team.getCompletedTime(id).isPresent()))
                .orElse(false);
        if (!prepared) {
            event.setCanceled(true);
            player.displayClientMessage(Component.literal(
                    "End verrouillé : termine Bâtons de Blaze, Automne, Arsenal et Le Fléau avec ton équipe."), true);
        }
    }
}
