package ro.horizonv2.vehicle;

import java.util.List;
import java.util.UUID;

import org.bukkit.Location;
import org.bukkit.NamespacedKey;
import org.bukkit.World;
import org.bukkit.attribute.Attribute;
import org.bukkit.entity.Interaction;
import org.bukkit.entity.Pig;
import org.bukkit.persistence.PersistentDataType;

/**
 * The shared part of a sedan: an Interaction anchor + an invisible Pig seat.
 * Renderers (display items or BetterModel) only add visuals on top.
 */
public final class SedanRigging {
    private SedanRigging() {
    }

    // Wheel/track layout: 16 units = 1 block, matches gen_sedan.py (P) exactly.
    // The invisible Pig is the BetterModel anchor; BetterModel inherits the
    // SCALE attribute, so the seat must stay at 1.0 or the sedan renders tiny.
    public static final double SEAT_SCALE = 1.0D;

    public static final double TRACK_HALF = 12.9 / 16.0;
    public static final double WHEEL_Z = 24.5 / 16.0;
    public static final double WHEEL_RADIUS = 5.2 / 16.0;

    public static HorizonSedan create(World world, Location location, UUID owner) {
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
                scale.setBaseValue(SEAT_SCALE);
            }
            var health = pig.getAttribute(Attribute.MAX_HEALTH);
            if (health != null) {
                health.setBaseValue(1024.0D);
                pig.setHealth(1024.0D);
            }
            tag(pig, tag, id, owner);
        });
        anchor.addPassenger(seat);

        HorizonSedan car = new HorizonSedan(id, anchor, seat, null, null, null, null, null, owner);
        car.yawDegrees = yaw;
        return car;
    }

    public static void tag(org.bukkit.entity.Entity entity, String tag, UUID id, UUID owner) {
        entity.addScoreboardTag("hzn2_vehicle");
        entity.addScoreboardTag(tag);
        if (owner != null) {
            entity.addScoreboardTag("hzn2_owner_" + owner.toString().replace('-', '_'));
        }
        entity.getPersistentDataContainer().set(
                new NamespacedKey("horizonv2", "vehicle_id"), PersistentDataType.STRING, id.toString());
    }

    public static void removeRig(HorizonSedan car) {
        car.removed = true;
        List.of(car.seat, car.anchor).forEach(org.bukkit.entity.Entity::remove);
    }
}
