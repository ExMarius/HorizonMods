package com.mrcrayfish.vehicle.paper.runtime;

import org.bukkit.Bukkit;
import org.bukkit.GameMode;
import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.World;
import org.bukkit.block.Block;
import org.bukkit.block.BlockFace;
import org.bukkit.block.BlockState;
import org.bukkit.entity.Player;
import org.bukkit.event.Event;
import org.bukkit.event.block.Action;
import org.bukkit.event.block.BlockPlaceEvent;
import org.bukkit.event.player.PlayerInteractEvent;
import org.bukkit.inventory.EquipmentSlot;
import org.bukkit.inventory.Inventory;
import org.bukkit.inventory.ItemStack;

/** A single experimental planting transaction. Not wired to a trailer yet.
 * The caller must ensure the tractor is coupled, working, grounded and moving
 * forward, and sample a bounded path. Existing protection plugins still need
 * integration tests: no synthetic event universally guarantees compatibility. */
final class SeederPlantingWork {
    private SeederPlantingWork() {}

    static boolean plant(World world, Player driver, Inventory inventory, int slot, int x, int y, int z) {
        if (world == null || driver == null || inventory == null || !driver.isOnline()
                || driver.getWorld() != world || driver.getGameMode() == GameMode.ADVENTURE
                || driver.getGameMode() == GameMode.SPECTATOR || slot < 0 || slot >= inventory.getSize()
                || y <= world.getMinHeight() || y >= world.getMaxHeight()
                || !world.isChunkLoaded(x >> 4,z >> 4)) return false;
        ItemStack supply=inventory.getItem(slot);
        // Do not accidentally consume named, enchanted, or otherwise custom items.
        if (supply == null || supply.getAmount() <= 0 || supply.hasItemMeta()) return false;
        Material crop=SeederPlantingRules.cropFor(supply.getType());
        if (crop == null) return false;
        Block target=world.getBlockAt(x,y,z), soil=target.getRelative(BlockFace.DOWN);
        if (!SeederPlantingRules.canPlant(soil.getType(),target.getType(),supply.getType())) return false;
        Location spawn=world.getSpawnLocation(); int radius=Bukkit.getSpawnRadius();
        if (!driver.isOp() && radius > 0 && Math.max(Math.abs(x-spawn.getBlockX()),
                Math.abs(z-spawn.getBlockZ())) <= radius) return false;
        ItemStack snapshot=supply.clone();
        PlayerInteractEvent interact=new PlayerInteractEvent(driver,Action.RIGHT_CLICK_BLOCK,
                snapshot.clone(),soil,BlockFace.UP,EquipmentSlot.HAND);
        Bukkit.getPluginManager().callEvent(interact);
        if (interact.useInteractedBlock()==Event.Result.DENY || interact.useItemInHand()==Event.Result.DENY
                || !sameSupply(inventory,slot,snapshot)
                || !SeederPlantingRules.canPlant(soil.getType(),target.getType(),snapshot.getType())) return false;
        BlockState before=target.getState();
        target.setType(crop,false);
        boolean committed=false;
        try {
            BlockPlaceEvent place=new BlockPlaceEvent(target,before,soil,snapshot.clone(),driver,true,EquipmentSlot.HAND);
            Bukkit.getPluginManager().callEvent(place);
            if (place.isCancelled() || !place.canBuild() || target.getType()!=crop
                    || soil.getType()!=Material.FARMLAND || !sameSupply(inventory,slot,snapshot)) return false;
            ItemStack current=inventory.getItem(slot);
            if (current.getAmount()==1) inventory.setItem(slot,null);
            else { current.setAmount(current.getAmount()-1); inventory.setItem(slot,current); }
            committed=true;
            return true;
        } finally {
            // Do not overwrite a different block placed by an event listener.
            if (!committed && target.getType()==crop) before.update(true,false);
        }
    }

    private static boolean sameSupply(Inventory inventory,int slot,ItemStack snapshot) {
        ItemStack current=inventory.getItem(slot);
        return current != null && current.getAmount()==snapshot.getAmount() && current.isSimilar(snapshot);
    }
}
