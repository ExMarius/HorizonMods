package com.mrcrayfish.vehicle.paper.physics;

import org.bukkit.util.BoundingBox;
import org.bukkit.util.Vector;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Predicate;

/** Rigid transverse implement collision approximation: short overlapping
 * rectangular probes across its axle, rather than a square as long as it is
 * wide. Probe boxes conservatively enclose each rotated slice; they are not
 * a continuously oriented physical mesh. No world access occurs here. */
final class TransverseCollisionMover {
    private static final double EPSILON=1e-7, SLICE=.2, PROBE_WIDTH=.46;
    private static final int SEARCH=14;
    private TransverseCollisionMover() {}

    static List<BoundingBox> boxes(double x,double y,double z,float yaw,double width,double depth,double height) {
        if (!Double.isFinite(x)||!Double.isFinite(y)||!Double.isFinite(z)||!Float.isFinite(yaw)
                || !Double.isFinite(width)||!Double.isFinite(depth)||!Double.isFinite(height)
                || width<=0||depth<=0||height<=0||width>8||depth>8||height>8)
            throw new IllegalArgumentException("Invalid implement collision dimensions");
        int count=(int)Math.ceil(width/PROBE_WIDTH);double slice=width/count;
        double a=Math.toRadians(yaw), c=Math.cos(a), s=Math.sin(a);
        // Two adjacent slice AABBs slightly overlap so obstacles between them
        // are not missed. Rotation makes each a conservative enclosure.
        double halfWidth=slice*.5+.005, halfDepth=depth*.5;
        double ex=Math.abs(c)*halfWidth+Math.abs(s)*halfDepth;
        double ez=Math.abs(s)*halfWidth+Math.abs(c)*halfDepth;
        List<BoundingBox> boxes=new ArrayList<>(count);
        for(int i=0;i<count;i++) {
            double offset=-width*.5+(i+.5)*slice;
            double cx=x+c*offset,cz=z+s*offset;
            boxes.add(new BoundingBox(cx-ex,y,cz-ez,cx+ex,y+height,cz+ez));
        }
        return boxes;
    }
    /** Conservative sweep across heading changes; a clear final orientation is
     * insufficient when the long ends cross an obstacle during the turn. */
    static boolean canRotate(double x,double y,double z,float from,float to,double width,double depth,double height,
                             Predicate<BoundingBox> collides) {
        if (!Float.isFinite(from)||!Float.isFinite(to)||collides==null) return false;
        double delta=((to-from)%360+540)%360-180;
        if (Math.abs(delta)<1e-5) return true;
        int steps=(int)Math.ceil(Math.abs(delta)/5.0);
        for(int i=1;i<=steps;i++) {
            float heading=(float)(from+delta*i/steps);
            for(BoundingBox box:boxes(x,y,z,heading,width,depth,height)) if(collides.test(box))return false;
        }
        return true;
    }
    static VehicleCollisionMover.Result move(List<BoundingBox> start,Vector requested,boolean wasOnGround,
                                             double stepHeight,Predicate<BoundingBox> collides) {
        if(start==null||start.isEmpty()||collides==null||requested==null||!Double.isFinite(stepHeight)
                ||stepHeight<0||!Double.isFinite(requested.getX())||!Double.isFinite(requested.getY())
                ||!Double.isFinite(requested.getZ())) throw new IllegalArgumentException("Invalid movement");
        Candidate normal=moveCandidate(start,requested,0,collides);
        boolean clipped=different(normal.movement.getX(),requested.getX())||different(normal.movement.getZ(),requested.getZ());
        boolean landed=requested.getY()<0&&different(normal.movement.getY(),requested.getY());
        Candidate selected=normal;
        if(clipped&&(wasOnGround||landed)&&stepHeight>0) {
            Candidate stepped=moveCandidate(start,requested,stepHeight,collides);
            if(horizontalSquared(stepped.movement)>horizontalSquared(normal.movement)+1e-9)selected=stepped;
        }
        boolean vertical=different(selected.movement.getY(),requested.getY());
        return new VehicleCollisionMover.Result(selected.movement,requested.getY()<0&&vertical,vertical);
    }
    private static Candidate moveCandidate(List<BoundingBox> start,Vector request,double step,Predicate<BoundingBox> collides) {
        List<BoundingBox> boxes=copy(start);Vector moved=new Vector();
        double y;
        if(step>0) {
            double up=resolve(boxes,1,step,collides);if(up<=EPSILON)return new Candidate(moved);
            shift(boxes,1,up);y=up;
        } else { y=resolve(boxes,1,request.getY(),collides);shift(boxes,1,y); }
        int first=Math.abs(request.getX())<Math.abs(request.getZ())?2:0,second=first==0?2:0;
        double v1=resolve(boxes,first,value(request,first),collides);shift(boxes,first,v1);
        double v2=resolve(boxes,second,value(request,second),collides);shift(boxes,second,v2);
        if(first==0){moved.setX(v1);moved.setZ(v2);}else{moved.setZ(v1);moved.setX(v2);}
        if(step>0){double down=resolve(boxes,1,request.getY()-y,collides);y+=down;}
        moved.setY(y);return new Candidate(moved);
    }
    private static double resolve(List<BoundingBox> boxes,int axis,double requested,Predicate<BoundingBox> collides) {
        if(Math.abs(requested)<=EPSILON)return 0;
        int count=Math.max(1,(int)Math.ceil(Math.abs(requested)/SLICE));double delta=requested/count,moved=0;
        List<BoundingBox> current=copy(boxes);
        for(int i=0;i<count;i++) {
            if(!anyCollide(current,axis,delta,collides)){shift(current,axis,delta);moved+=delta;continue;}
            double clear=0,blocked=delta;
            for(int j=0;j<SEARCH;j++){double mid=(clear+blocked)*.5;if(anyCollide(current,axis,mid,collides))blocked=mid;else clear=mid;}
            moved+=clear;break;
        }
        return moved;
    }
    private static boolean anyCollide(List<BoundingBox> boxes,int axis,double amount,Predicate<BoundingBox> collision) {
        for(BoundingBox box:boxes)if(collision.test(shiftOne(box.clone(),axis,amount)))return true;
        return false;
    }
    private static List<BoundingBox> copy(List<BoundingBox> boxes){List<BoundingBox> out=new ArrayList<>(boxes.size());for(BoundingBox b:boxes)out.add(b.clone());return out;}
    private static void shift(List<BoundingBox> boxes,int axis,double amount){for(BoundingBox b:boxes)shiftOne(b,axis,amount);}
    private static BoundingBox shiftOne(BoundingBox b,int axis,double amount){return b.shift(axis==0?amount:0,axis==1?amount:0,axis==2?amount:0);}
    private static double value(Vector v,int axis){return axis==0?v.getX():v.getZ();}
    private static boolean different(double a,double b){return Math.abs(a-b)>1e-5;}
    private static double horizontalSquared(Vector v){return v.getX()*v.getX()+v.getZ()*v.getZ();}
    private record Candidate(Vector movement) {}
}
