package com.mrcrayfish.vehicle.paper.runtime;
import org.bukkit.*;import org.bukkit.entity.*;import org.bukkit.inventory.*;import org.bukkit.event.*;import org.bukkit.event.block.*;import org.bukkit.event.player.*;
public class SeederTransactionSmoke {
 static void check(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args){World w=new World();Player p=new Player(w);Inventory inv=new Inventory();inv.setItem(0,new ItemStack(Material.CARROT,3));w.getBlockAt(1,63,1).type=Material.FARMLAND;
  check(SeederPlantingWork.plant(w,p,inv,0,1,64,1));check(w.getBlockAt(1,64,1).type==Material.CARROTS);check(inv.getItem(0).getAmount()==2);
  check(!SeederPlantingWork.plant(w,p,inv,0,1,64,1));check(inv.getItem(0).getAmount()==2);
  w.getBlockAt(1,64,1).type=Material.AIR;Bukkit.manager.hook=e->{if(e instanceof BlockPlaceEvent v)v.cancelled=true;};
  check(!SeederPlantingWork.plant(w,p,inv,0,1,64,1));check(w.getBlockAt(1,64,1).type==Material.AIR);check(inv.getItem(0).getAmount()==2);
  Bukkit.manager.hook=e->{if(e instanceof PlayerInteractEvent v)v.item=Event.Result.DENY;};check(!SeederPlantingWork.plant(w,p,inv,0,1,64,1));
  Bukkit.manager.hook=e->{};w.loaded=false;check(!SeederPlantingWork.plant(w,p,inv,0,1,64,1));w.loaded=true;inv.getItem(0).meta=true;check(!SeederPlantingWork.plant(w,p,inv,0,1,64,1));inv.getItem(0).meta=false;
  Bukkit.manager.hook=e->{if(e instanceof BlockPlaceEvent) inv.setItem(0,new ItemStack(Material.POTATO,2));};
  check(!SeederPlantingWork.plant(w,p,inv,0,1,64,1));check(w.getBlockAt(1,64,1).type==Material.AIR);check(inv.getItem(0).type==Material.POTATO);
  Bukkit.manager.hook=e->{};inv.setItem(0,new ItemStack(Material.WHEAT_SEEDS,20));
  for(int x=-2;x<=1;x++)for(int z=0;z<=1;z++)w.getBlockAt(x,63,z).type=Material.FARMLAND;
  Location start=new Location(w,0,64,0),forward=new Location(w,0,64,.8),back=new Location(w,0,64,-.8);
  check(SeederWorkController.work(start,start,p,inv,true,true)==0);
  check(SeederWorkController.work(start,back,p,inv,true,true)==0);
  check(SeederWorkController.work(start,forward,p,inv,false,true)==0);
  check(SeederWorkController.work(start,forward,p,inv,true,false)==0);
  int planted=SeederWorkController.work(start,forward,p,inv,true,true);check(planted>0);check(inv.getItem(0).amount==20-planted);
  System.out.println("PASS: planting, consumption, occupied cells, event denial, rollback, inventory race, unloaded chunk, custom metadata, movement and hitch gates (fake Bukkit only)");
 }
}
