package ro.horizonv2.vehicle;

import java.util.List;
import java.util.Locale;

import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.block.Block;
import org.bukkit.entity.Entity;
import org.bukkit.entity.ItemDisplay;
import org.bukkit.entity.Pig;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.block.Action;
import org.bukkit.event.player.PlayerInteractEntityEvent;
import org.bukkit.event.player.PlayerInteractEvent;
import org.bukkit.event.player.PlayerJoinEvent;
import org.bukkit.inventory.ItemStack;

public final class HorizonListener implements Listener {
    private final HorizonV2Plugin plugin;
    private final VehicleRegistry registry;

    public HorizonListener(HorizonV2Plugin plugin, VehicleRegistry registry) {
        this.plugin = plugin;
        this.registry = registry;
    }

    @EventHandler
    public void onJoin(PlayerJoinEvent event) {
        PackSender.send(plugin, event.getPlayer());
    }

    @EventHandler(priority = EventPriority.HIGHEST)
    public void onInteract(PlayerInteractEvent event) {
        Player player = event.getPlayer();
        if (event.getHand() != org.bukkit.inventory.EquipmentSlot.HAND) {
            return;
        }
        Action action = event.getAction();
        if (action != Action.RIGHT_CLICK_AIR && action != Action.RIGHT_CLICK_BLOCK) {
            return;
        }
        ItemStack held = event.getItem();
        if (!SpawnItem.isSedanSpawn(held)) {
            return;
        }
        // Don't hijack interactions with containers/doors while holding the spawn item.
        Block clicked = event.getClickedBlock();
        if (clicked != null && action == Action.RIGHT_CLICK_BLOCK) {
            String name = clicked.getType().name();
            if (name.endsWith("_CHEST") || name.endsWith("_SHULKER_BOX") || name.endsWith("_DOOR")
                    || name.endsWith("_FENCE_GATE") || name.endsWith("_TRAPDOOR")
                    || name.equals("BARREL") || name.equals("CRAFTING_TABLE") || name.equals("FURNACE")
                    || name.equals("BLAST_FURNACE") || name.equals("SMOKER")) {
                return;
            }
        }
        Location at = player.getLocation().clone();
        double yaw = Math.toRadians(at.getYaw());
        at.setX(at.getX() - Math.sin(yaw) * 3.0D);
        at.setZ(at.getZ() + Math.cos(yaw) * 3.0D);
        at.setYaw(player.getLocation().getYaw());
        HorizonSedan car = registry.spawn(at.getWorld(), at, player.getUniqueId());
        player.startRiding(car.seat);
        player.setSneaking(false);
        event.setCancelled(true);
        player.sendRichMessage("<green>Sedan spawnat.</green> <gray>Nv2 despawn înte vehiculul tău din apropiere.</gray>");
    }

    @EventHandler
    public void onInteractEntity(PlayerInteractEntityEvent event) {
        Entity target = event.getRightClicked();
        if (!(target instanceof Pig pig)) {
            return;
        }
        if (!pig.getScoreboardTags().contains("hzn2_vehicle")) {
            return;
        }
        event.setCancelled(true);
        event.getPlayer().startRiding(pig);
    }
}
