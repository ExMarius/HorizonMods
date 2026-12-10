package com.mrcrayfish.vehicle.paper.render;

import io.papermc.paper.entity.TeleportFlag;
import org.bukkit.Color;
import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.NamespacedKey;
import org.bukkit.entity.Entity;
import org.bukkit.entity.ItemDisplay;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.meta.LeatherArmorMeta;
import org.bukkit.util.Transformation;
import org.joml.Matrix3f;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

/**
 * Experimental E90 rig. Requires candidate assets and client validation of
 * item yaw, UVs, pivots, steering, and actual passenger positions.
 */
final class E90CandidateRig {
    private record Piece(ItemDisplay display, E90CandidateGroups.Group group) {}
    private final List<Piece> pieces = new ArrayList<>();
    private static final float BODY_Y = .011818574F;
    private static final float WHEEL_X = .8514375F;
    private static final float WHEEL_Y = .4544375F;
    private static final float WHEEL_Z = 1.5859756F;
    // The source item model is compressed by PACK_SCALE=.5.
    private static final float MODEL_SCALE = 2.0F;
    private static final Quaternionf ITEM_YAW = new Quaternionf().rotateY((float)Math.PI);

    E90CandidateRig(Location location, UUID id, List<Entity> all) {
        if (location.getWorld() == null) throw new IllegalArgumentException("Missing world");
        for (E90CandidateGroups.Group group : E90CandidateGroups.ALL) {
            ItemDisplay display = location.getWorld().spawn(location, ItemDisplay.class, e -> {
                e.setItemStack(model(group.model()));
                e.setItemDisplayTransform(ItemDisplay.ItemDisplayTransform.NONE);
                e.setInterpolationDelay(0);
                e.setInterpolationDuration(1);
                e.setTeleportDuration(3);
                e.setInvulnerable(true);
                e.setPersistent(false);
                e.setShadowRadius(0);
                e.setShadowStrength(0);
            });
            display.addScoreboardTag(LandVehicleRig.ENTITY_TAG);
            display.addScoreboardTag("mcv_" + id);
            all.add(display);
            pieces.add(new Piece(display, group));
        }
    }

    private static ItemStack model(String name) {
        ItemStack stack = new ItemStack(Material.LEATHER_HORSE_ARMOR);
        LeatherArmorMeta meta = (LeatherArmorMeta) stack.getItemMeta();
        meta.setItemModel(new NamespacedKey("horizonvehicles", name));
        meta.setColor(Color.fromRGB(0xFFFFFF));
        stack.setItemMeta(meta);
        return stack;
    }

    static Quaternionf basis(E90CandidateGroups.Group g) {
        Matrix3f m = new Matrix3f();
        m.setColumn(0, new Vector3f(g.ux(), g.uy(), g.uz()));
        m.setColumn(1, new Vector3f(g.vx(), g.vy(), g.vz()));
        m.setColumn(2, new Vector3f(g.nx(), g.ny(), g.nz()));
        return new Quaternionf().setFromNormalized(m);
    }

    void update(Location anchor, Vector3f driverSeat, Quaternionf chassis, float steering,
                float frontSpin, float rearSpin, float wheelie, float roll, Vector3f pivot) {
        for (Piece p : pieces) {
            int wheel = p.group().wheel();
            Vector3f centre;
            Quaternionf rotation = new Quaternionf(chassis);
            if (wheel < 0) {
                centre = new Vector3f(0, BODY_Y, 0);
            } else {
                boolean front = wheel % 2 == 1;
                centre = new Vector3f(wheel < 2 ? -WHEEL_X : WHEEL_X,
                        WHEEL_Y, front ? WHEEL_Z : -WHEEL_Z);
                rotation.rotateY((float)Math.toRadians(front ? steering : 0))
                        .rotateX((float)Math.toRadians(-(front ? frontSpin : rearSpin)));
            }
            centre = SourceTransforms.chassisPoint(centre, pivot, wheelie, roll).sub(driverSeat);
            Quaternionf orient = rotation.mul(basis(p.group()));
            p.display().teleport(anchor, TeleportFlag.EntityState.RETAIN_PASSENGERS);
            p.display().setRotation(anchor.getYaw(), 0);
            p.display().setTransformation(new Transformation(centre, orient,
                    new Vector3f(MODEL_SCALE), new Quaternionf(ITEM_YAW)));
        }
    }

    boolean valid() { return pieces.stream().allMatch(p -> p.display().isValid()); }
    void hideWheels() {
        for (Piece p : pieces) if (p.group().wheel() >= 0 && p.display().isValid())
            p.display().setItemStack(new ItemStack(Material.AIR));
    }
    void showWheels() {
        for (Piece p : pieces) if (p.group().wheel() >= 0 && p.display().isValid())
            p.display().setItemStack(model(p.group().model()));
    }
}
