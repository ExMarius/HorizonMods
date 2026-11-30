package com.mrcrayfish.vehicle.paper.render;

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
import java.util.List;
import java.util.Objects;
import java.util.UUID;

/** Experimental multipart renderer. Not yet registered by TrailerRig.
 * Every part shares the candidate exporter bone pivot; rotations are not rounded.
 * The caller owns interaction, collision, cleanup, hitch alignment and inventory. */
final class SeederRig {
    private static final float PIXEL=1F/16F;
    private final List<Piece> pieces=new ArrayList<>();
    private Location lastAnchor;
    private Pose lastPose;
    private static final class Piece {
        private final ItemDisplay entity;
        private final SeederParts.Part part;
        private Quaternionf lastRotation;
        Piece(ItemDisplay entity, SeederParts.Part part) { this.entity=entity; this.part=part; }
        ItemDisplay entity() { return entity; }
        SeederParts.Part part() { return part; }
    }
    private record Pose(UUID world,double x,double y,double z,float yaw,float wheel,float pitch,boolean coupled) {}

    SeederRig(Location location,UUID id,List<Entity> owner) {
        World world=Objects.requireNonNull(location.getWorld());
        try {
            for (SeederParts.Part part:SeederParts.PARTS) {
                ItemStack stack=new ItemStack(Material.LEATHER_HORSE_ARMOR);
                LeatherArmorMeta meta=(LeatherArmorMeta) stack.getItemMeta();
                meta.setColor(Color.fromRGB(0xFFFFFF));meta.setItemModel(new NamespacedKey("vehicle",part.item()));
                stack.setItemMeta(meta);
                ItemDisplay display=world.spawn(location,ItemDisplay.class,e->{
                    e.setItemStack(stack);e.setItemDisplayTransform(ItemDisplay.ItemDisplayTransform.FIXED);
                    e.setInterpolationDelay(0);e.setInterpolationDuration(2);e.setTeleportDuration(2);
                    e.setInvulnerable(true);e.setPersistent(false);e.setShadowRadius(0);e.setShadowStrength(0);
                });
                pieces.add(new Piece(display,part));
                display.addScoreboardTag(LandVehicleRig.ENTITY_TAG);display.addScoreboardTag("mcv_"+id);
            }
        } catch (RuntimeException ex) {
            for (Piece p:pieces) p.entity().remove();
            throw ex;
        }
        for(Piece p:pieces) owner.add(p.entity());
    }

    void update(Location root,float wheelDegrees,float drawbarDegrees,boolean coupled) {
        if (!valid() || root.getWorld()==null || !Float.isFinite(wheelDegrees)
                || !Float.isFinite(drawbarDegrees) || !Float.isFinite(root.getYaw())) return;
        Pose pose=new Pose(root.getWorld().getUID(),root.getX(),root.getY(),root.getZ(),
                root.getYaw(),wheelDegrees,drawbarDegrees,coupled);
        if (pose.equals(lastPose)) return;
        Location anchor=root.clone();anchor.setYaw(0);anchor.setPitch(0);
        boolean moved=lastAnchor==null||!lastAnchor.equals(anchor);
        Quaternionf facing=Cl1000Rig.worldFacing(root.getYaw(),new Quaternionf());
        for(Piece piece:pieces) {
            SeederParts.Part p=piece.part();
            Vector3f pivot=new Vector3f(p.x()*PIXEL,p.y()*PIXEL,p.z()*PIXEL);
            Vector3f translation=new Quaternionf(facing).transform(pivot);
            Quaternionf animate=animation(p.bone(),wheelDegrees,drawbarDegrees);
            Quaternionf partRotation=new Quaternionf().rotateZ(radians(p.rz())).rotateY(radians(p.ry())).rotateX(radians(p.rx()));
            Quaternionf left=Cl1000Rig.continuous(new Quaternionf(facing).mul(animate).mul(partRotation),piece.lastRotation);
            piece.lastRotation=new Quaternionf(left);
            ItemDisplay display=piece.entity();
            if(moved){display.teleport(anchor);display.setRotation(0,0);}
            if(p.bone().equals("picior_sprijin"))display.setVisibleByDefault(!coupled);
            display.setInterpolationDelay(-1);display.setInterpolationDelay(0);
            display.setTransformation(new Transformation(translation,left,
                    new Vector3f(SeederParts.DISPLAY_SCALE),new Quaternionf().rotateY((float)Math.PI)));
        }
        lastAnchor=anchor.clone();lastPose=pose;
    }
    static Quaternionf animation(String bone,float wheel,float drawbar) {
        return switch (bone) {
            case "bara_articulata" -> new Quaternionf().rotateX(radians(drawbar));
            case "roata_stanga", "roata_dreapta" -> new Quaternionf().rotateX(radians(wheel));
            default -> new Quaternionf();
        };
    }
    boolean valid(){return pieces.stream().allMatch(p->p.entity().isValid());}
    private static float radians(float deg){return (float)Math.toRadians(deg);}
}
