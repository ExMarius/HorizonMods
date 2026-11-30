package com.mrcrayfish.vehicle.paper.runtime;

import org.bukkit.GameMode;
import org.bukkit.Location;
import org.bukkit.World;
import org.bukkit.entity.Player;
import org.bukkit.inventory.Inventory;
import org.bukkit.inventory.ItemStack;

/** Bounded, permission-aware seeding pass. Experimental and not registered in
 * PaperTrailer: the rig must first supply an explicitly verified aligned hitch
 * after collision resolution. No item is removed unless the cell is planted. */
final class SeederWorkController {
    private static final int MAX_PLANTS_PER_TICK=20;
    private SeederWorkController() {}

    static int work(Location previous, Location current, Player driver, Inventory inventory,
                    boolean hitchAligned, boolean onGround) {
        if (previous==null || current==null || driver==null || inventory==null
                || !hitchAligned || !onGround || !driver.isOnline()
                || driver.getGameMode()==GameMode.ADVENTURE || driver.getGameMode()==GameMode.SPECTATOR) return 0;
        World world=current.getWorld();
        if (world==null || previous.getWorld()!=world || driver.getWorld()!=world
                || Math.abs(previous.getY()-current.getY())>.1) return 0;
        // The 21 visual tubes do not imply 21 block rows. Sample the actual
        // four-block-wide footprint; the path rejects stopped, reverse and teleports.
        var cells=DiscHarrowWorkPath.sample(previous.getX(),previous.getZ(),current.getX(),current.getZ(),current.getYaw());
        int y=(int)Math.floor(current.getY()+.25), planted=0;
        for (DiscHarrowWorkPath.Cell cell:cells) {
            if (planted>=MAX_PLANTS_PER_TICK) break;
            int slot=firstSupply(inventory);
            if (slot<0) break;
            if (SeederPlantingWork.plant(world,driver,inventory,slot,cell.x(),y,cell.z())) planted++;
        }
        return planted;
    }

    private static int firstSupply(Inventory inventory) {
        for (int i=0;i<inventory.getSize();i++) {
            ItemStack stack=inventory.getItem(i);
            if (stack!=null && stack.getAmount()>0 && !stack.hasItemMeta()
                    && SeederPlantingRules.cropFor(stack.getType())!=null) return i;
        }
        return -1;
    }
}
