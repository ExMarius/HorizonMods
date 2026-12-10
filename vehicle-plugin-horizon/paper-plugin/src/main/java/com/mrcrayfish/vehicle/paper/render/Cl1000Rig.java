package com.mrcrayfish.vehicle.paper.render;

import io.papermc.paper.entity.TeleportFlag;
import com.mrcrayfish.vehicle.paper.vehicle.LandVehicleSpec;
import org.bukkit.Color;
import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.NamespacedKey;
import org.bukkit.World;
import org.bukkit.entity.Entity;
import org.bukkit.entity.ItemDisplay;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.meta.LeatherArmorMeta;
import org.bukkit.util.Transformation;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.UUID;

/**
 * CL1000 multipart display renderer. Draft vehicle is not publicly registered yet.
 * The generated models and pivots are produced by the experimental Blockbench
 * conversion; UVs, axes, pivot positions and passenger position require an
 * actual client check. This class does not implement harvesting or controls.
 */
final class Cl1000Rig {
    private static final float SCALE = LandVehicleSpec.CL1000_SCALE;
    private static final float WHEEL_WIDTH = .82F;
    private static final float PIXEL = SCALE / 16.0F;
    private static final Quaternionf ITEM_YAW = new Quaternionf().rotateY((float) Math.PI);
    private final List<Piece> pieces = new ArrayList<>();
    private final Map<String, Cl1000Parts.Bone> bones = new HashMap<>();

    private static final class Piece {
        private final ItemDisplay display;
        private final Cl1000Parts.Part part;
        private final Cl1000Parts.Bone bone;
        private Vector3f lastTranslation;
        private Quaternionf lastRotation;
        Piece(ItemDisplay display, Cl1000Parts.Part part, Cl1000Parts.Bone bone) {
            this.display = display; this.part = part; this.bone = bone;
        }
        ItemDisplay display() { return display; }
        Cl1000Parts.Part part() { return part; }
        Cl1000Parts.Bone bone() { return bone; }
    }
    private Location lastAnchor;
    private Pose lastPose;

    // Snapshot only values consumed by update; equal poses require no display
    // work. Never skip validity checks, and cache after the update succeeds.
    record Pose(UUID world, double x, double y, double z, float yaw,
                float qx, float qy, float qz, float qw, float header, float pipe,
                float reel, float frontSpin, float rearSpin, float steering) {
        static Pose capture(Location root, Quaternionf chassis, float header, float pipe,
                            float reel, float frontSpin, float rearSpin, float steering) {
            return new Pose(root.getWorld().getUID(), root.getX(), root.getY(), root.getZ(), root.getYaw(),
                    chassis.x, chassis.y, chassis.z, chassis.w, header, pipe, reel,
                    frontSpin, rearSpin, steering);
        }
    }

    Cl1000Rig(Location location, UUID vehicleId, List<Entity> ownerEntities) {
        World world = Objects.requireNonNull(location.getWorld(), "vehicle world");
        for (Cl1000Parts.Bone bone : Cl1000Parts.BONES) bones.put(bone.name(), bone);
        // Clean up a partial spawn if an entity/model construction fails.
        try {
            for (Cl1000Parts.Part part : Cl1000Parts.PARTS) {
                Cl1000Parts.Bone bone = Objects.requireNonNull(bones.get(part.bone()), "missing combine bone");
                ItemStack item = item(part.item());
                ItemDisplay display = world.spawn(location, ItemDisplay.class, entity -> {
                    entity.setItemStack(item);
                    entity.setItemDisplayTransform(ItemDisplay.ItemDisplayTransform.FIXED);
                    entity.setInterpolationDelay(0);
                    entity.setInterpolationDuration(2);
                    entity.setTeleportDuration(2);
                    entity.setInvulnerable(true);
                    entity.setPersistent(false);
                    entity.setShadowRadius(0);
                    entity.setShadowStrength(0);
                });
                pieces.add(new Piece(display, part, bone));
                display.addScoreboardTag(LandVehicleRig.ENTITY_TAG);
                display.addScoreboardTag("mcv_" + vehicleId);
            }
        } catch (RuntimeException exception) {
            for (Piece piece : pieces) piece.display().remove();
            throw exception;
        }
        for (Piece piece : pieces) ownerEntities.add(piece.display());
    }

    static String paintModelName(String name, Integer rgb) {
        return rgb == null ? name : name + "_paint";
    }

    private static ItemStack item(String name) { return item(name, null); }

    private static ItemStack item(String name, Integer rgb) {
        ItemStack stack = new ItemStack(Material.LEATHER_HORSE_ARMOR);
        LeatherArmorMeta meta = (LeatherArmorMeta) stack.getItemMeta();
        meta.setItemModel(new NamespacedKey("vehicle", paintModelName(name, rgb)));
        meta.setColor(Color.fromRGB(rgb == null ? 0xFFFFFF : rgb));
        stack.setItemMeta(meta);
        return stack;
    }

    void applyColor(Integer rgb) {
        for (Piece piece : pieces) {
            if (piece.display().isValid()) piece.display().setItemStack(item(piece.part().item(), rgb));
        }
    }

    /**
     * Render around the physical root, with world yaw composed into the
     * display transformation instead of the entity's byte-quantized yaw.
     * Angles are degrees: header -16..0, pipe 0..90, wheel/reel unbounded.
     */
    void update(Location root, Quaternionf chassis,
                float headerDegrees, float pipeDegrees, float reelDegrees,
                float frontSpinDegrees, float rearSpinDegrees, float steeringDegrees) {
        if (!valid() || !finite(headerDegrees, pipeDegrees, reelDegrees, frontSpinDegrees, rearSpinDegrees, steeringDegrees)) return;
        if (root.getWorld() == null) return;
        Pose pose = Pose.capture(root, chassis, headerDegrees, pipeDegrees, reelDegrees,
                frontSpinDegrees, rearSpinDegrees, steeringDegrees);
        if (pose.equals(lastPose)) return;
        float header = radians(-Math.max(-16.0F, Math.min(0.0F, headerDegrees)));
        float pipe = radians(-Math.max(0.0F, Math.min(90.0F, pipeDegrees)));
        Quaternionf headerRotation = new Quaternionf().rotateX(header);
        Location anchor = root.clone();
        anchor.setYaw(0F);
        anchor.setPitch(0F);
        boolean moved = lastAnchor == null || !lastAnchor.equals(anchor);
        Quaternionf chassisFacing = worldFacing(root.getYaw(), chassis);
        Vector3f headerPivot = point(bones.get("header_assembly"));
        for (Piece piece : pieces) {
            Cl1000Parts.Part part = piece.part();
            Vector3f pivot = point(piece.bone());
            Quaternionf animation = boneAnimation(part.bone(), headerRotation, pipe,
                    reelDegrees, frontSpinDegrees, rearSpinDegrees, steeringDegrees);
            boolean wheel = part.bone().startsWith("wheel_");
            // Move the narrower tire toward the chassis by half the removed
            // width, keeping its inner face at the original attachment point.
            if (wheel) {
                float halfWidth = part.bone().equals("wheel_fl") || part.bone().equals("wheel_fr")
                        ? 6.01342F * PIXEL : 4.29530F * PIXEL;
                pivot.x -= Math.signum(pivot.x) * halfWidth * (1F - WHEEL_WIDTH);
            }
            if (part.bone().equals("reel") || part.bone().equals("intake_auger")) {
                pivot.sub(headerPivot);
                headerRotation.transform(pivot);
                pivot.add(headerPivot);
            }
            Quaternionf partRotation = new Quaternionf()
                    .rotateZ(radians(part.rotationZ()))
                    .rotateY(radians(part.rotationY()))
                    .rotateX(radians(part.rotationX()));
            // The authored front is -Z; land-vehicle forward is +Z in the
            // Paper rig's local space. Rotate the complete model, not the
            // individual parts, around the vehicle root before chassis pitch.
            Vector3f translation = new Quaternionf(chassisFacing).transform(pivot);
            Quaternionf left = continuous(new Quaternionf(chassisFacing).mul(animation).mul(partRotation),
                    piece.lastRotation);
            ItemDisplay display = piece.display();
            if (moved) {
                display.teleport(anchor, TeleportFlag.EntityState.RETAIN_PASSENGERS);
                display.setRotation(0F, 0F);
            }
            // Rotation metadata updates when yaw or articulation changes;
            // unchanged pieces send nothing while driving straight or parked.
            if (!translation.equals(piece.lastTranslation) || !left.equals(piece.lastRotation)) {
                // Force a fresh zero-delay interpolation start in the same
                // metadata batch, even when the previous delay was also zero.
                display.setInterpolationDelay(-1);
                display.setInterpolationDelay(0);
                display.setTransformation(new Transformation(translation, left,
                        new Vector3f(Cl1000Parts.DISPLAY_SCALE * SCALE * (wheel ? WHEEL_WIDTH : 1F),
                                Cl1000Parts.DISPLAY_SCALE * SCALE, Cl1000Parts.DISPLAY_SCALE * SCALE), new Quaternionf(ITEM_YAW)));
                piece.lastTranslation = new Vector3f(translation);
                piece.lastRotation = new Quaternionf(left);
            }
        }
        lastAnchor = anchor.clone();
        lastPose = pose;
    }

    /** Only explicitly articulated bones receive an independent animation.
     *  Body, cab and seat remain rigidly attached to the chassis. */
    static Quaternionf boneAnimation(String bone, Quaternionf header, float pipeRadians,
                                     float reelDegrees, float frontSpin, float rearSpin, float steering) {
        return switch (bone) {
            case "header_assembly" -> new Quaternionf(header);
            case "reel", "intake_auger" -> headerChildRotation(bone, header, reelDegrees);
            case "unloading_auger" -> new Quaternionf().rotateY(pipeRadians);
            case "wheel_fl", "wheel_fr" -> new Quaternionf().rotateX(radians(frontSpin));
            case "wheel_rl", "wheel_rr" -> new Quaternionf()
                    .rotateY(radians(Math.max(-45F, Math.min(45F, -steering))))
                    .rotateX(radians(rearSpin));
            default -> new Quaternionf();
        };
    }

    // The intake is a fixed part of the header, not a spinning auger. It
    // follows the header pivot; only the reel gets an independent rotation.
    static Quaternionf headerChildRotation(String bone, Quaternionf header, float reelDegrees) {
        Quaternionf rotation = new Quaternionf(header);
        if (bone.equals("reel")) rotation.rotateX(radians(reelDegrees));
        return rotation;
    }

    /** Bukkit's yaw maps local (x,z) to (x cos-yaw - z sin-yaw,
     * x sin-yaw + z cos-yaw); JOML's Y rotation therefore uses -yaw. */
    static Quaternionf worldFacing(float yaw, Quaternionf chassis) {
        return new Quaternionf().rotateY(radians(-yaw)).mul(chassis).rotateY((float) Math.PI);
    }

    /** q and -q are identical rotations: retain a continuous hemisphere so
     * interpolation across yaw wrap and wheel-angle wrap is unambiguous. */
    static Quaternionf continuous(Quaternionf rotation, Quaternionf previous) {
        if (previous != null && rotation.x * previous.x + rotation.y * previous.y
                + rotation.z * previous.z + rotation.w * previous.w < 0F) {
            rotation.set(-rotation.x, -rotation.y, -rotation.z, -rotation.w);
        }
        return rotation;
    }

    boolean valid() { return pieces.stream().allMatch(piece -> piece.display().isValid()); }
    private static Vector3f point(Cl1000Parts.Bone bone) {
        return new Vector3f(bone.x() * PIXEL, bone.y() * PIXEL, bone.z() * PIXEL);
    }
    private static float radians(float degrees) { return (float) Math.toRadians(degrees); }
    private static boolean finite(float... values) {
        for (float value : values) if (!Float.isFinite(value)) return false;
        return true;
    }
}
