package com.mrcrayfish.vehicle.paper.vehicle;

import org.bukkit.Location;
import org.bukkit.entity.Player;
import org.bukkit.inventory.ItemStack;

import java.util.List;

/**
 * CL1000 runtime state, owned and ticked by its LandVehicle. It starts in a
 * safe state: header raised, threshing and unloading off. Geometry is a draft
 * derived from the model manifest, not yet calibrated in Minecraft.
 */
final class CombineController {
    static final String STORAGE_KEY = "cl1000_hopper";
    // Provisional shared capacity, in individual items, not 27 inventory slots.
    private static final int CAPACITY = 27 * 64;
    private static final double HEADER_CENTER_Z = 41.42103D / 16.0D;
    private static final double HEADER_HALF_WIDTH = 2.25D;
    private CombineHopper hopper = new CombineHopper(CAPACITY, 0, 0);
    private boolean lowered;
    private boolean thresh;
    private boolean pipeOpen;
    private float header = -16F;
    private float pipe;
    private float reelAngle;
    private float reelSpeed;

    List<ItemStack> storageSnapshot() { return hopper.storageSnapshot(); }
    void restore(List<ItemStack> contents) { hopper = CombineHopper.fromStorage(CAPACITY, contents); }
    boolean toggleHeader() { return lowered = !lowered; }
    boolean toggleThresh() { return thresh = !thresh; }
    boolean togglePipe() { return pipeOpen = !pipeOpen; }
    int wheat() { return hopper.wheat(); }
    int seeds() { return hopper.seeds(); }
    int capacity() { return hopper.capacity(); }
    float header() { return header; }
    float pipe() { return pipe; }
    float reel() { return reelAngle; }

    void tick(Location previous, Location current, Player driver, boolean enginePowered, boolean onGround) {
        // Machinery is disabled if the driver leaves; it cannot restart on its own.
        if (driver == null || !enginePowered) thresh = false;
        header = approach(header, lowered ? 0F : -16F, .8F);
        pipe = approach(pipe, pipeOpen ? 90F : 0F, 3F);
        boolean working = thresh && driver != null && enginePowered && header > -6F;
        reelSpeed = approach(reelSpeed, working ? 4F : 0F, .12F);
        reelAngle = (reelAngle - reelSpeed) % 360F;
        if (!working || reelSpeed < 1.0F || !onGround || previous.getWorld() == null
                || !previous.getWorld().equals(current.getWorld())) return;
        double dx = current.getX() - previous.getX(), dz = current.getZ() - previous.getZ();
        double yaw = Math.toRadians(current.getYaw());
        double forwardDistance = -Math.sin(yaw) * dx + Math.cos(yaw) * dz;
        if (forwardDistance <= 1.0E-4D) return;
        CombineHarvest.harvestSweep(headerCenter(previous), headerCenter(current), HEADER_HALF_WIDTH, driver, hopper);
    }

    private static Location headerCenter(Location root) {
        double yaw = Math.toRadians(root.getYaw());
        // Paper land-vehicle +Z is forward; .25 samples crops at ground height.
        return root.clone().add(-Math.sin(yaw) * HEADER_CENTER_Z, .25D,
                Math.cos(yaw) * HEADER_CENTER_Z);
    }

    private static float approach(float current, float target, float step) {
        return current < target ? Math.min(target, current + step) : Math.max(target, current - step);
    }
}
