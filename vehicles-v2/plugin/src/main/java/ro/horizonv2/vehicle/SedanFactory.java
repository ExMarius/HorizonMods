package ro.horizonv2.vehicle;

import java.util.List;
import java.util.UUID;

import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.NamespacedKey;
import org.bukkit.World;
import org.bukkit.attribute.Attribute;
import org.bukkit.entity.Interaction;
import org.bukkit.entity.ItemDisplay;
import org.bukkit.entity.ItemStack;
import org.bukkit.entity.Pig;
import org.bukkit.persistence.PersistentDataType;

/** Spawns the entity rig for a sedan at a given location. */
public final class SedanFactory {
    private SedanFactory() {
    }

    // Wheel/track layout: 16 units = 1 block, matches gen_sedan.py (P) exactly.
    static final double TRACK_HALF = 12.2 / 16.0;   // wheel center x offset from centre
    static final double WHEEL_Z = 24.5 / 16.0;      // wheel center z offset from centre
    static final double WHEEL_RADIUS = 5.2 / 16.0;  // wheel radius in blocks

    public static HorizonSedan spawn(World world, Location location, UUID owner) {
        UUID id = UUID.randomUUID();
        String tag = "hzn2_" + id.toString().replace('-', '_');

        float yaw = location.getYaw();

        Interaction anchor = world.spawn(location, Interaction.class, entity -> {
            entity.setInteractionWidth(2.0F);
            entity.setInteractionHeight(1.4F);
            entity.setResponsive(false);
            entity.setInvulnerable(true);
            entity.setPersistent(false);
            entity.setGravity(false);
            entity.setSilent(true);
            entity.setCollidable(false);
            tag(entity, tag, id, owner);
        });

        Pig seat = world.spawn(location, Pig.class, pig -> {
            pig.setAI(false);
            pig.setGravity(false);
            pig.setCollidable(false);
            pig.setInvisible(true);
            pig.setInvulnerable(true);
            pig.setSilent(true);
            pig.setSaddle(true);
            pig.setPersistent(false);
            pig.setRemoveWhenFarAway(false);
            var scale = pig.getAttribute(Attribute.SCALE);
            if (scale != null) {
                scale.setBaseValue(0.5D);
            }
            var health = pig.getAttribute(Attribute.MAX_HEALTH);
            if (health != null) {
                health.setBaseValue(1024.0D);
                pig.setHealth(1024.0D);
            }
            tag(pig, tag, id, owner);
        });
        anchor.addPassenger(seat);

        ItemDisplay body = display(world, location, SpawnItem.BODY_MODEL, tag, id, owner);
        ItemDisplay fl = display(world, location, SpawnItem.WHEEL_MODEL, tag, id, owner);
        ItemDisplay fr = display(world, location, SpawnItem.WHEEL_MODEL, tag, id, owner);
        ItemDisplay rl = display(world, location, SpawnItem.WHEEL_MODEL, tag, id, owner);
        ItemDisplay rr = display(world, location, SpawnItem.WHEEL_MODEL, tag, id, owner);

        HorizonSedan car = new HorizonSedan(id, anchor, seat, body, fl, fr, rl, rr, owner);
        car.yawDegrees = yaw;
        SedanGeometry.placeAll(car);
        return car;
    }

    private static ItemDisplay display(World world, Location location, NamespacedKey model,
                                       String tag, UUID id, UUID owner) {
        org.bukkit.inventory.ItemStack stack = new org.bukkit.inventory.ItemStack(Material.PAPER);
        var meta = stack.getItemMeta();
        meta.setItemModel(model);
        stack.setItemMeta(meta);
        return world.spawn(location, ItemDisplay.class, disp -> {
            disp.setItemStack(stack);
            disp.setItemDisplayTransform(ItemDisplay.ItemDisplayTransform.NONE);
            disp.setInterpolationDelay(0);
            disp.setInterpolationDuration(1);
            disp.setTeleportDuration(1);
            disp.setInvulnerable(true);
            disp.setPersistent(false);
            disp.setShadowRadius(0.0F);
            disp.setShadowStrength(0.0F);
            tag(disp, tag, id, owner);
        });
    }

    private static void tag(org.bukkit.entity.Entity entity, String tag, UUID id, UUID owner) {
        entity.addScoreboardTag("hzn2_vehicle");
        entity.addScoreboardTag(tag);
        if (owner != null) {
            entity.addScoreboardTag("hzn2_owner_" + owner.toString().replace('-', '_'));
        }
        entity.getPersistentDataContainer().set(
                new NamespacedKey("horizonv2", "vehicle_id"), PersistentDataType.STRING, id.toString());
    }

    public static void remove(HorizonSedan car) {
        car.removed = true;
        List.of(car.body, car.wheelFrontLeft, car.wheelFrontRight,
                car.wheelRearLeft, car.wheelRearRight, car.seat, car.anchor)
                .forEach(org.bukkit.entity.Entity::remove);
    }
}
