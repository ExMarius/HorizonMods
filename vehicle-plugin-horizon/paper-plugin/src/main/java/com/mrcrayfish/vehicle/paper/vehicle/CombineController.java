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
    // Provisional shared capacity, in individual items, not 27 inventory slots.
    private static final int CAPACITY = 27 * 64;
    private static final double HEADER_CENTER_Z = 41.42103D / 16.0D;
    private static final double HEADER_HALF_WIDTH = 2.25D;
    private CombineHopper hopper = new CombineHopper(CAPACITY, 0, 0);
    private boolean lowered;
    private boolean thresh;
    private boolean pipeOpen;
    private boolean unloading;
    private float header = -16F;
    private float pipe;
    private float reelAngle;
    private float reelSpeed;

    List<ItemStack> storageSnapshot() { return hopper.storageSnapshot(); }
    void restore(List<ItemStack> contents) { hopper = CombineHopper.fromStorage(CAPACITY, contents); }
    boolean toggleHeader() { return lowered = !lowered; }
    boolean toggleThresh() { return thresh = !thresh; }
    boolean togglePipe() { pipeOpen = !pipeOpen; if (!pipeOpen) unloading = false; return pipeOpen; }
    String toggleUnload(Location root, Collection<PaperTrailer> trailers) {
        if (unloading) { unloading = false; return "Descărcare oprită."; }
        if (pipe < 89.99F) return "Deschide complet tubul înainte de descărcare.";
        if (hopper.wheat() + hopper.seeds() == 0) return "Buncărul este gol.";
        if (root.getWorld() == null || alignedTrailer(root, trailers) == null)
            return "Așază gura tubului deasupra unei remorci agricole.";
        unloading = true;
        return "Descărcare pornită; se oprește dacă remorca se depărtează sau se umple.";
    }
    /** Stop immediately when the driver leaves or the vehicle cannot work. */
    void stopWork() { thresh = false; unloading = false; reelSpeed = 0F; }
    int wheat() { return hopper.wheat(); }
    int seeds() { return hopper.seeds(); }
    int capacity() { return hopper.capacity(); }
    float header() { return header; }
    float pipe() { return pipe; }
    float reel() { return reelAngle; }

    void tick(Location previous, Location current, Player driver, boolean enginePowered, boolean onGround,
              Collection<PaperTrailer> trailers, int tickCount) {
        // Machinery is disabled if the driver leaves; it cannot restart on its own.
        if (driver == null || !enginePowered) { thresh = false; unloading = false; }
        header = approach(header, lowered ? 0F : -16F, .8F);
        pipe = approach(pipe, pipeOpen ? 90F : 0F, 3F);
        boolean working = thresh && driver != null && enginePowered && header > -6F;
        reelSpeed = approach(reelSpeed, working ? 4F : 0F, .12F);
        reelAngle = (reelAngle - reelSpeed) % 360F;
        if (unloading) unload(current, trailers, tickCount, driver);
        if (!working || reelSpeed < 1.0F || !onGround || previous.getWorld() == null
                || !previous.getWorld().equals(current.getWorld())) return;
        double dx = current.getX() - previous.getX(), dz = current.getZ() - previous.getZ();
        double yaw = Math.toRadians(current.getYaw());
        double forwardDistance = -Math.sin(yaw) * dx + Math.cos(yaw) * dz;
        if (forwardDistance <= 1.0E-4D) return;
        CombineHarvest.harvestSweep(headerCenter(previous), headerCenter(current), HEADER_HALF_WIDTH, driver, hopper);
    }

    /** Only a fully opened pipe can unload; both trailer positions and pipe
     * outlet are recalculated from current transforms every tick. */
    private void unload(Location root, Collection<PaperTrailer> trailers, int tickCount, Player driver) {
        if (pipe < 89.99F || hopper.wheat() + hopper.seeds() == 0 || root.getWorld() == null) {
            unloading = false;
            if (driver != null) driver.sendMessage("Descărcare oprită: tub închis sau buncăr gol.");
            return;
        }
        Location outlet = pipeOutlet(root, pipe);
        PaperTrailer selected = alignedTrailer(root, trailers);
        if (selected == null) {
            unloading = false;
            if (driver != null) driver.sendMessage("Descărcare oprită: remorca nu mai este sub tub.");
            return;
        }
        Material visual = hopper.wheat() > 0 ? Material.WHEAT : Material.WHEAT_SEEDS;
        int moved = hopper.unload(selected, 4);
        if (moved == 0) {
            unloading = false;
            if (driver != null) driver.sendMessage("Descărcare oprită: nu mai încape recoltă în remorcă.");
            return;
        }
        if (tickCount % 3 == 0) {
            double top = selected.spec().kind() == TrailerSpec.Kind.TRACTOR_TRAILER_MODERN ? 2.15D : 1.25D;
            double fall = Math.max(0.1D, outlet.getY() - (selected.location().getY() + top));
            Location particle = outlet.clone().subtract(0, fall * .5D, 0);
            root.getWorld().spawnParticle(Particle.ITEM, particle, 3, .08D, fall * .35D, .08D, 0D,
                    new ItemStack(visual));
        }
    }

    private PaperTrailer alignedTrailer(Location root, Collection<PaperTrailer> trailers) {
        Location outlet = pipeOutlet(root, pipe);
        PaperTrailer selected = null;
        double closest = Double.POSITIVE_INFINITY;
        for (PaperTrailer trailer : trailers) {
            if (!trailer.spec().isFarmTrailer() || trailer.inventory() == null || !trailer.isInLoadedChunk()
                    || !trailer.rig().valid()) continue;
            Location at = trailer.location();
            if (!root.getWorld().equals(at.getWorld())) continue;
            double dx = outlet.getX() - at.getX(), dz = outlet.getZ() - at.getZ();
            double distance = dx * dx + dz * dz;
            if (distance > 25D || distance >= closest) continue;
            double yaw = Math.toRadians(at.getYaw());
            double x = dx * Math.cos(yaw) + dz * Math.sin(yaw);
            double z = -dx * Math.sin(yaw) + dz * Math.cos(yaw);
            // Usable open area derived from each server JSON model, scaled 2x.
            boolean large = trailer.spec().kind() == TrailerSpec.Kind.TRACTOR_TRAILER_MODERN;
            double halfX = large ? 1.00D : .81D;
            double halfZ = large ? 1.99D : 1.06D;
            double top = large ? 2.15D : 1.25D;
            double relativeY = outlet.getY() - at.getY();
            if (Math.abs(x) >= halfX || Math.abs(z) >= halfZ
                    || relativeY < top || relativeY > top + 4D) continue;
            closest = distance;
            selected = trailer;
        }
        return selected;
    }

    private static Location pipeOutlet(Location root, float pipeDegrees) {
        // Source BB bounds and the same 4.8-block scale/pivot as Cl1000Parts.
        // First rotate about the unloading-auger hinge, then reverse the
        // source's -Z front to Paper's +Z-forward local frame.
        double pivotX = -.82129754D, pivotZ = 1.03087248D;
        double dx = -.82416107D - pivotX, dz = 5.07108367D - pivotZ;
        double angle = Math.toRadians(-pipeDegrees), cos = Math.cos(angle), sin = Math.sin(angle);
        double x = -(pivotX + dx * cos + dz * sin);
        double z = -(pivotZ - dx * sin + dz * cos);
        double yaw = Math.toRadians(root.getYaw());
        return root.clone().add(x * Math.cos(yaw) - z * Math.sin(yaw), 2.57101031D,
                x * Math.sin(yaw) + z * Math.cos(yaw));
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
