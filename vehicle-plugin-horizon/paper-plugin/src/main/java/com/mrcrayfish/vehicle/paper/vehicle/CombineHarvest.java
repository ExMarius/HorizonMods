package com.mrcrayfish.vehicle.paper.vehicle;

import org.bukkit.Bukkit;
import org.bukkit.GameMode;
import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.World;
import org.bukkit.block.Block;
import org.bukkit.block.data.Ageable;
import org.bukkit.block.data.BlockData;
import org.bukkit.entity.Player;
import org.bukkit.event.block.BlockBreakEvent;
import org.bukkit.inventory.ItemStack;

import java.util.Collection;
import java.util.HashSet;
import java.util.List;
import java.util.Objects;
import java.util.Set;

/**
 * Bounded, server-thread harvesting primitive for the future CL1000 tick loop.
 * It is deliberately not registered or invoked until the rig, controls and
 * persistent hopper are wired together. Coordinates are world-space points at
 * crop height and are supplied from the actual header transform by the caller.
 */
final class CombineHarvest {
    private static final double MAX_SWEEP_DISTANCE = 4.0D;
    private static final int MAX_BLOCKS_PER_TICK = 128;
    private static final double MAX_HEADER_WIDTH = 7.0D;

    private CombineHarvest() {}

    /** Lightweight bounded look-ahead for automation. It never loads chunks,
     * modifies blocks, fires events or credits items. The normal harvest path
     * still applies protection checks and capacity accounting. */
    static boolean hasMatureAhead(Location root, double near, double far, double halfWidth) {
        World world = root.getWorld();
        if (world == null || !Float.isFinite(root.getYaw())) return false;
        int y = floor(root.getY() + .25D);
        if (y < world.getMinHeight() || y >= world.getMaxHeight()) return false;
        double yaw = Math.toRadians(root.getYaw());
        double fx = -Math.sin(yaw), fz = Math.cos(yaw), rx = Math.cos(yaw), rz = Math.sin(yaw);
        int rows = Math.max(1, (int) Math.ceil((far - near) / .65D));
        int cols = Math.max(1, (int) Math.ceil(2D * halfWidth / .65D));
        Set<BlockPos> visited = new HashSet<>();
        for (int row = 0; row <= rows; row++) {
            double depth = near + (far - near) * row / rows;
            for (int col = 0; col <= cols; col++) {
                double across = -halfWidth + 2D * halfWidth * col / cols;
                int x = floor(root.getX() + fx * depth + rx * across);
                int z = floor(root.getZ() + fz * depth + rz * across);
                if (!visited.add(new BlockPos(x, y, z))) continue;
                if (visited.size() > MAX_BLOCKS_PER_TICK) return false;
                if (!world.isChunkLoaded(x >> 4, z >> 4)) continue;
                Block block = world.getBlockAt(x, y, z);
                if (block.getType() == Material.WHEAT && block.getBlockData() instanceof Ageable crop
                        && crop.getAge() == crop.getMaximumAge()) return true;
            }
        }
        return false;
    }

    /**
     * Only call after confirming forward motion, active threshing, lowered
     * header and a live driver. No unloaded chunk is loaded by this method.
     * Refuse large steps (teleports) rather than harvesting a skipped path.
     * Header width and position still require calibration in Minecraft.
     */
    static int harvestBand(Location previous, Location current, double near, double far, double halfWidth,
                           Player driver, CombineHopper hopper) {
        Set<BlockPos> visited = new HashSet<>();
        int harvested = 0;
        for (int i = 0; i <= 4 && visited.size() < MAX_BLOCKS_PER_TICK; i++) {
            double depth = near + (far - near) * i / 4D;
            harvested += harvestSweep(headerPoint(previous, depth), headerPoint(current, depth), halfWidth,
                    driver, hopper, visited);
        }
        return harvested;
    }

    private static Location headerPoint(Location root, double depth) {
        double yaw = Math.toRadians(root.getYaw());
        return root.clone().add(-Math.sin(yaw) * depth, .25D, Math.cos(yaw) * depth);
    }

    private static int harvestSweep(Location previous, Location current, double halfWidth,
                            Player driver, CombineHopper hopper, Set<BlockPos> visited) {
        if (!Bukkit.isPrimaryThread()) throw new IllegalStateException("Harvest must run on the server thread");
        Objects.requireNonNull(previous, "previous");
        Objects.requireNonNull(current, "current");
        Objects.requireNonNull(hopper, "hopper");
        World world = current.getWorld();
        if (world == null || !world.equals(previous.getWorld()) || driver == null || !driver.isOnline()
                || !world.equals(driver.getWorld()) || driver.getGameMode() == GameMode.SPECTATOR
                || driver.getGameMode() == GameMode.ADVENTURE || !Double.isFinite(halfWidth)
                || halfWidth <= 0 || halfWidth > MAX_HEADER_WIDTH / 2) return 0;
        double dx = current.getX() - previous.getX(), dy = current.getY() - previous.getY();
        double dz = current.getZ() - previous.getZ();
        double distance = Math.sqrt(dx * dx + dy * dy + dz * dz);
        if (!Double.isFinite(distance) || distance < 1.0E-4D || distance > MAX_SWEEP_DISTANCE
                || !Float.isFinite(current.getYaw())) return 0;

        double radians = Math.toRadians(current.getYaw());
        double rightX = Math.cos(radians), rightZ = Math.sin(radians);
        int alongSteps = Math.max(1, (int) Math.ceil(distance / .35D));
        int acrossSteps = Math.max(1, (int) Math.ceil(2 * halfWidth / .35D));
        int harvested = 0;
        for (int a = 0; a <= alongSteps; a++) {
            double t = (double) a / alongSteps;
            double x = previous.getX() + dx * t, y = previous.getY() + dy * t, z = previous.getZ() + dz * t;
            if (y < world.getMinHeight() || y >= world.getMaxHeight()) continue;
            for (int b = 0; b <= acrossSteps; b++) {
                double offset = -halfWidth + 2 * halfWidth * b / acrossSteps;
                int bx = floor(x + rightX * offset), by = floor(y), bz = floor(z + rightZ * offset);
                BlockPos pos = new BlockPos(bx, by, bz);
                if (!visited.add(pos)) continue;
                if (visited.size() > MAX_BLOCKS_PER_TICK) return harvested;
                if (!world.isChunkLoaded(bx >> 4, bz >> 4)) continue;
                if (harvestBlock(world.getBlockAt(bx, by, bz), driver, hopper)) harvested++;
            }
        }
        return harvested;
    }

    private static boolean harvestBlock(Block block, Player driver, CombineHopper hopper) {
        BlockData data = block.getBlockData();
        if (block.getType() != Material.WHEAT || !(data instanceof Ageable crop)
                || crop.getAge() != crop.getMaximumAge()) return false;

        // Follow the server's existing machinery convention, but never bypass
        // cancelled events or a plugin that suppresses drops or changes the block.
        BlockBreakEvent event = new BlockBreakEvent(block, driver);
        Bukkit.getPluginManager().callEvent(event);
        if (event.isCancelled() || !event.isDropItems() || !data.equals(block.getBlockData())) return false;
        // User-selected yield, rather than vanilla loot randomness.
        Collection<ItemStack> drops = List.of(new ItemStack(Material.WHEAT, 2),
                new ItemStack(Material.WHEAT_SEEDS, 1));
        if (!hopper.canAcceptHarvest(drops)) return false;
        // No duplicate item entities are spawned: loot is placed in the hopper.
        // There is no cross-file crash transaction; persistent saving is future work.
        block.setType(Material.AIR, true);
        if (!hopper.addHarvest(drops)) {
            throw new IllegalStateException("Hopper changed during synchronous crop removal");
        }
        return true;
    }

    private static int floor(double n) { return (int) Math.floor(n); }
    private record BlockPos(int x, int y, int z) {}
}
