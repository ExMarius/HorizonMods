package com.mrcrayfish.vehicle.paper.vehicle;

import com.mrcrayfish.vehicle.paper.runtime.PaperTrailer;
import org.bukkit.Bukkit;
import org.bukkit.Material;
import org.bukkit.inventory.Inventory;
import org.bukkit.inventory.ItemStack;

import java.util.ArrayList;
import java.util.Collection;
import java.util.List;
import java.util.Map;
import java.util.Objects;

/**
 * CL1000 hopper accounting. Not yet connected to a vehicle, persistence, or tick loop.
 * All methods mutating state, including unloading, must run on the server thread.
 * Only unmodified vanilla wheat and seeds can be represented by these counters.
 */
final class CombineHopper {
    private final int capacity;
    private int wheat;
    private int seeds;

    CombineHopper(int capacity, int wheat, int seeds) {
        if (capacity <= 0 || wheat < 0 || seeds < 0 || (long) wheat + seeds > capacity) {
            throw new IllegalArgumentException("Invalid combine hopper contents or capacity");
        }
        this.capacity = capacity;
        this.wheat = wheat;
        this.seeds = seeds;
    }

    /**
     * Restore from the existing vehicle storage snapshot representation. A null
     * list represents a new/legacy vehicle with an empty hopper. Reject corrupt
     * or incompatible data instead of clamping amounts or dropping metadata.
     * The vehicle manager is not yet wired to use this method.
     */
    static CombineHopper fromStorage(int capacity, List<ItemStack> contents) {
        requireMainThread();
        if (contents == null) return new CombineHopper(capacity, 0, 0);
        long wheat = 0, seeds = 0;
        for (ItemStack stack : contents) {
            if (stack == null || stack.getAmount() <= 0 || stack.hasItemMeta()
                    || stack.getAmount() > stack.getMaxStackSize()) {
                throw new IllegalArgumentException("Invalid saved combine hopper stack");
            }
            if (stack.getType() == Material.WHEAT) wheat += stack.getAmount();
            else if (stack.getType() == Material.WHEAT_SEEDS) seeds += stack.getAmount();
            else throw new IllegalArgumentException("Unsupported item in saved combine hopper");
            if (wheat + seeds > capacity) throw new IllegalArgumentException("Saved hopper exceeds capacity");
        }
        return new CombineHopper(capacity, (int) wheat, (int) seeds);
    }

    /** Detached snapshot for StoredVehicle's existing item-list storage format. */
    List<ItemStack> storageSnapshot() {
        requireMainThread();
        List<ItemStack> result = new ArrayList<>();
        appendStacks(result, Material.WHEAT, wheat);
        appendStacks(result, Material.WHEAT_SEEDS, seeds);
        return result;
    }

    private static void appendStacks(List<ItemStack> output, Material type, int count) {
        int maxStack = type.getMaxStackSize();
        while (count > 0) {
            int amount = Math.min(count, maxStack);
            output.add(new ItemStack(type, amount));
            count -= amount;
        }
    }

    int wheat() { return wheat; }
    int seeds() { return seeds; }
    int capacity() { return capacity; }
    int remaining() { return capacity - wheat - seeds; }

    /**
     * Accept an entire harvest or none of it. Reject unknown or customized drops
     * rather than silently discarding item metadata or unrelated plugin drops.
     * A caller must handle the block break event and remove the block itself.
     */
    boolean canAcceptHarvest(Collection<ItemStack> drops) {
        requireMainThread();
        Objects.requireNonNull(drops, "drops");
        long addWheat = 0, addSeeds = 0;
        for (ItemStack stack : drops) {
            if (stack == null || stack.getAmount() <= 0 || stack.hasItemMeta()) return false;
            if (stack.getType() == Material.WHEAT) addWheat += stack.getAmount();
            else if (stack.getType() == Material.WHEAT_SEEDS) addSeeds += stack.getAmount();
            else return false;
            if (addWheat + addSeeds > remaining()) return false;
        }
        if (addWheat + addSeeds == 0) return false;
        return true;
    }

    boolean addHarvest(Collection<ItemStack> drops) {
        if (!canAcceptHarvest(drops)) return false;
        for (ItemStack stack : drops) {
            if (stack.getType() == Material.WHEAT) wheat += stack.getAmount();
            else seeds += stack.getAmount();
        }
        return true;
    }

    /**
     * Transfer at most maxItems to an existing farm trailer. The caller must
     * check the outlet's live alignment, pipe state, and trailer liveness first.
     * The Bukkit inventory reports leftovers; only accepted items are deducted.
     * This is not an atomic disk transaction across hopper/trailer persistence.
     */
    int unload(PaperTrailer trailer, int maxItems) {
        requireMainThread();
        if (trailer == null || !trailer.spec().isFarmTrailer() || maxItems <= 0) return 0;
        Inventory inventory = trailer.inventory();
        if (inventory == null) return 0;
        int movedWheat = insert(inventory, trailer, Material.WHEAT, Math.min(wheat, maxItems));
        wheat -= movedWheat;
        int movedSeeds = insert(inventory, trailer, Material.WHEAT_SEEDS,
                Math.min(seeds, maxItems - movedWheat));
        seeds -= movedSeeds;
        return movedWheat + movedSeeds;
    }

    private static int insert(Inventory inventory, PaperTrailer trailer, Material material, int count) {
        if (count <= 0) return 0;
        ItemStack sample = new ItemStack(material);
        if (!trailer.accepts(sample)) return 0;
        int accepted = 0;
        while (accepted < count) {
            int amount = Math.min(sample.getMaxStackSize(), count - accepted);
            ItemStack offered = new ItemStack(material, amount);
            Map<Integer, ItemStack> leftovers = inventory.addItem(offered);
            int rejected = 0;
            for (ItemStack left : leftovers.values()) rejected += left.getAmount();
            accepted += amount - rejected;
            if (rejected != 0) break;
        }
        return accepted;
    }

    private static void requireMainThread() {
        if (!Bukkit.isPrimaryThread()) throw new IllegalStateException("Combine hopper must run on the server thread");
    }
}
