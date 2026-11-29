package com.mrcrayfish.vehicle.paper.vehicle;

import com.mrcrayfish.vehicle.paper.runtime.PaperTrailer;
import org.bukkit.Location;
import org.bukkit.Color;
import org.bukkit.GameMode;
import org.bukkit.Material;
import org.bukkit.Particle;
import org.bukkit.entity.Player;
import org.bukkit.inventory.ItemStack;

import java.util.Collection;
import java.util.List;

/**
 * CL1000 runtime state, owned and ticked by its LandVehicle. It starts in a
 * safe state: header raised, threshing and unloading off. Geometry is a draft
 * derived from the model manifest, not yet calibrated in Minecraft.
 */
final class CombineController {
    static final String STORAGE_KEY = "cl1000_hopper";
    // User-selected shared capacity, in individual items.
    private static final int CAPACITY = 1200;
    private static final double HEADER_NEAR_Z = 3.4D * (double) LandVehicleSpec.CL1000_SCALE;
    private static final double HEADER_FAR_Z = 4.2D * (double) LandVehicleSpec.CL1000_SCALE;
    private static final double HEADER_HALF_WIDTH = 2.4D * (double) LandVehicleSpec.CL1000_SCALE;
    private CombineHopper hopper = new CombineHopper(CAPACITY, 0, 0);
    private boolean lowered;
    private int cropMisses;
    private boolean pipeOpen;
    private float header = -16F;
    private float pipe;
    private float reelAngle;
    private float augerAngle;

    List<ItemStack> storageSnapshot() { return hopper.storageSnapshot(); }
    void restore(List<ItemStack> contents) { hopper = CombineHopper.fromStorage(CAPACITY, contents); }
    /** Safety stop when driver leaves or the engine cannot operate. */
    void stopWork() { lowered = false; cropMisses = 0; }

    /** Three consecutive empty checks avoid flicker between rows. */
    void observeCrops(boolean eligible, boolean crops) {
        if (!eligible) { stopWork(); return; }
        if (crops) { lowered = true; cropMisses = 0; }
        else if (++cropMisses >= 3) { lowered = false; cropMisses = 3; }
    }
    int wheat() { return hopper.wheat(); }
    int seeds() { return hopper.seeds(); }
    int capacity() { return hopper.capacity(); }
    float header() { return header; }
    float pipe() { return pipe; }
    float reel() { return reelAngle; }
    float auger() { return augerAngle; }

    void tick(Location previous, Location current, Player driver, boolean enginePowered, boolean onGround,
              Collection<PaperTrailer> trailers, int tickCount) {
        if (tickCount % 2 == 0) pipeOpen = trailerNearOpenOutlet(current, trailers, pipeOpen);
        boolean eligible = driver != null && driver.isOnline() && enginePowered && onGround
                && hopper.remaining() >= 3 && driver.getGameMode() != GameMode.ADVENTURE
                && driver.getGameMode() != GameMode.SPECTATOR && current.getWorld() != null
                && current.getWorld().equals(driver.getWorld());
        if (!eligible) stopWork();
        else if (tickCount % 4 == 0) observeCrops(true, CombineHarvest.hasMatureAhead(current,
                HEADER_NEAR_Z - .3D, HEADER_FAR_Z + 4.8D, HEADER_HALF_WIDTH));
        boolean working = advanceMechanisms(driver != null, enginePowered);
        if (tickCount % 2 == 0) unload(current, trailers);
        if (working && onGround && current.getWorld() != null && tickCount % 4 == 0)
            current.getWorld().spawnParticle(Particle.BLOCK, headerCenter(current, HEADER_NEAR_Z),
                    5, HEADER_HALF_WIDTH * .65D, .15D, .25D, .02D, Material.HAY_BLOCK.createBlockData());
        if (!working || !onGround || previous.getWorld() == null
                || !previous.getWorld().equals(current.getWorld())) return;
        double dx = current.getX() - previous.getX(), dz = current.getZ() - previous.getZ();
        double yaw = Math.toRadians(current.getYaw());
        double forwardDistance = -Math.sin(yaw) * dx + Math.cos(yaw) * dz;
        if (forwardDistance <= 0 || Math.hypot(dx, dz) <= .02D) return;
        // One shared set across all strips prevents duplicate block lookups
        // and repeated protection events during the same tick.
        CombineHarvest.harvestBand(previous, current, HEADER_NEAR_Z, HEADER_FAR_Z, HEADER_HALF_WIDTH, driver, hopper);
    }

    /** Detect the trailer near the fully-open outlet, not around the rear or
     * opposite side of the combine. Hysteresis avoids pipe oscillation. */
    private static boolean trailerNearOpenOutlet(Location root, Collection<PaperTrailer> trailers, boolean wasOpen) {
        if (root.getWorld() == null) return false;
        Location target = pipeOutlet(root, 90F);
        for (PaperTrailer trailer : trailers) {
            if (!trailer.spec().isFarmTrailer() || trailer.inventory() == null || !trailer.isInLoadedChunk()
                    || !trailer.rig().valid()) continue;
            Location at = trailer.location();
            if (!root.getWorld().equals(at.getWorld())) continue;
            double top = trailer.spec().kind() == TrailerSpec.Kind.TRACTOR_TRAILER_MODERN ? 2.15D : 1.25D;
            if (target.getY() < at.getY() + top || target.getY() > at.getY() + top + 4D) continue;
            double dx = target.getX() - at.getX(), dz = target.getZ() - at.getZ();
            if (pipeProximity(wasOpen, dx * dx + dz * dz)) return true;
        }
        return false;
    }

    static boolean pipeProximity(boolean wasOpen, double distanceSquared) {
        double radius = wasOpen ? 4.8D : 4.0D;
        return Double.isFinite(distanceSquared) && distanceSquared >= 0 && distanceSquared <= radius * radius;
    }

    /** Single-tick mechanism update, independent from world scanning. */
    boolean advanceMechanisms(boolean driverPresent, boolean enginePowered) {
        if (!driverPresent || !enginePowered) lowered = false;
        header = approach(header, lowered ? 0F : -16F, 2.5F);
        pipe = approach(pipe, pipeOpen ? 90F : 0F, 3F);
        boolean working = lowered && driverPresent && enginePowered && header > -6F;
        if (working) {
            reelAngle = (reelAngle - (float) Math.toDegrees(.22D)) % 360F;
            augerAngle = (augerAngle - (float) Math.toDegrees(.35D)) % 360F;
        }
        return working;
    }

    /** Check all nearby compatible trailers every two ticks; only actual
     * accepted items are removed from the hopper. No command latch. */
    private void unload(Location root, Collection<PaperTrailer> trailers) {
        if (!pipeOpen || pipe < 85F || hopper.wheat() + hopper.seeds() == 0 || root.getWorld() == null) return;
        Location outlet = pipeOutlet(root, pipe);
        for (PaperTrailer trailer : trailers) {
            if (!trailer.spec().isFarmTrailer() || trailer.inventory() == null || !trailer.isInLoadedChunk()
                    || !trailer.rig().valid()) continue;
            Location at = trailer.location();
            if (!root.getWorld().equals(at.getWorld())) continue;
            double dx = outlet.getX() - at.getX(), dz = outlet.getZ() - at.getZ();
            if (dx * dx + dz * dz > 2.2D * 2.2D) continue;
            double top = trailer.spec().kind() == TrailerSpec.Kind.TRACTOR_TRAILER_MODERN ? 2.15D : 1.25D;
            if (outlet.getY() < at.getY() + top) continue;
            if (hopper.unload(trailer, 25) == 0) continue;
            int grain = 0;
            for (ItemStack item : trailer.inventory().getStorageContents()) {
                if (item != null && (item.getType() == Material.WHEAT || item.getType() == Material.WHEAT_SEEDS))
                    grain += item.getAmount();
            }
            boolean modern = trailer.spec().kind() == TrailerSpec.Kind.TRACTOR_TRAILER_MODERN;
            double surface = at.getY() + (modern ? 1.165D : .58D)
                    + Math.max(.025D, (modern ? .94D : .64D) * Math.min(1D, grain / (27D * 64D)));
            // Never emit below one block above the trailer's ground anchor,
            // even when its visible load is still lower. Dust has no gravity,
            // unlike FALLING_DUST which can keep falling under the trailer.
            double endY = grainStreamEndY(outlet.getY(), at.getY(), surface);
            var grainDust = new Particle.DustOptions(Color.fromRGB(224, 177, 64), .85F);
            for (int step = 0; step <= 7; step++) {
                double y = outlet.getY() + (endY - outlet.getY()) * step / 7D;
                root.getWorld().spawnParticle(Particle.DUST, outlet.getX(), y, outlet.getZ(),
                        1, .025D, 0D, .025D, 0D, grainDust);
            }
            break;
        }
    }

    static double grainStreamEndY(double outletY, double trailerY, double surfaceY) {
        return Math.min(outletY, Math.max(trailerY + 1D, surfaceY));
    }

    /** World point of Object_597's bottom-face centre, transformed by the
     * same source pivot, Y rotation and model-facing correction as Cl1000Rig.
     * Source values are calculated from the approved bbmodel at 4.8-block scale;
     * client visual rendering and seat height still require in-game validation. */
    static Location pipeOutlet(Location root, float pipeDegrees) {
        double pivotX = -.82129754D, pivotZ = 1.03087248D;
        double dx = -.82416107D - pivotX, dz = 4.92790694D - pivotZ;
        double angle = Math.toRadians(-pipeDegrees), cos = Math.cos(angle), sin = Math.sin(angle);
        double x = -(pivotX + dx * cos + dz * sin);
        double z = -(pivotZ - dx * sin + dz * cos);
        double yaw = Math.toRadians(root.getYaw());
        return root.clone().add((double) LandVehicleSpec.CL1000_SCALE * (x * Math.cos(yaw) - z * Math.sin(yaw)), (double) LandVehicleSpec.CL1000_SCALE * 2.57101031D,
                (double) LandVehicleSpec.CL1000_SCALE * (x * Math.sin(yaw) + z * Math.cos(yaw)));
    }

    private static Location headerCenter(Location root, double depth) {
        double yaw = Math.toRadians(root.getYaw());
        return root.clone().add(-Math.sin(yaw) * depth, .25D, Math.cos(yaw) * depth);
    }

    private static float approach(float current, float target, float step) {
        return current < target ? Math.min(target, current + step) : Math.max(target, current - step);
    }
}
