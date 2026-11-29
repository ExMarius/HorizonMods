package com.mrcrayfish.vehicle.paper.vehicle;

import com.mrcrayfish.vehicle.paper.runtime.PaperTrailer;
import org.bukkit.Location;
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
    private boolean pipeOpen;
    private float header = -16F;
    private float pipe;
    private float reelAngle;
    private float augerAngle;

    List<ItemStack> storageSnapshot() { return hopper.storageSnapshot(); }
    void restore(List<ItemStack> contents) { hopper = CombineHopper.fromStorage(CAPACITY, contents); }
    boolean toggleWork() { return lowered = !lowered; }
    /** Safety stop when driver leaves or the engine cannot operate. */
    void stopWork() { lowered = false; }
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
        // Scan the scaled header depth in multiple strips, sweeping the
        // actual movement. Shared, already-removed wheat cannot be collected twice.
        for (int i = 0; i <= 4; i++) {
            double depth = HEADER_NEAR_Z + (HEADER_FAR_Z - HEADER_NEAR_Z) * i / 4.0D;
            CombineHarvest.harvestSweep(headerCenter(previous, depth), headerCenter(current, depth), HEADER_HALF_WIDTH, driver, hopper);
        }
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
            double fall = Math.max(.1D, outlet.getY() - surface);
            // A narrow continuous-looking column, rather than particles scattered
            // throughout the trailer. It exists only while items transfer.
            var powder = Material.YELLOW_CONCRETE_POWDER.createBlockData();
            for (int step = 0; step < 5; step++) {
                Location point = outlet.clone().subtract(0, fall * step / 5D, 0);
                root.getWorld().spawnParticle(Particle.FALLING_DUST, point, 2, .035D, .04D, .035D, 0D, powder);
            }
            break;
        }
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
