package com.mrcrayfish.vehicle.paper.physics;

import org.bukkit.util.BoundingBox;
import org.bukkit.util.Vector;
import org.junit.jupiter.api.Test;
import java.util.List;
import java.util.function.Predicate;
import static org.junit.jupiter.api.Assertions.*;

class TransverseCollisionMoverTest {
    static final BoundingBox FLOOR=new BoundingBox(-30,-1,-30,30,0,30);
    static Predicate<BoundingBox> terrain(BoundingBox... obstacles) {
        return b -> {if (b.overlaps(FLOOR)) return true;for(var o:obstacles)if(b.overlaps(o))return true;return false;};
    }
    @Test void wideDoesNotMeanLong() {
        var parts=TransverseCollisionMover.boxes(0,0,-1.2,0,4.1,1.05,1.6);
        assertTrue(parts.size()>1);
        assertEquals(-1.725,parts.getFirst().getMinZ(),1e-6);
        assertEquals(-.675,parts.getFirst().getMaxZ(),1e-6);
        assertTrue(parts.getFirst().getMinX() < -2.04);
        assertTrue(parts.getLast().getMaxX() > 2.04);
    }
    @Test void climbsOneBlockOnlyWhenFrontReachesIt() {
        var step=new BoundingBox(-10,0,0,10,1,10);
        var probes=TransverseCollisionMover.boxes(0,0,-1.2,0,4.1,1.05,1.6);
        var before=TransverseCollisionMover.move(probes,new Vector(0,-.08,.3),true,1,terrain(step));
        assertEquals(.3,before.movement().getZ(),1e-5);
        assertEquals(0,before.movement().getY(),1e-4);
        var crossing=TransverseCollisionMover.move(probes,new Vector(0,-.08,.9),true,1,terrain(step));
        assertEquals(.9,crossing.movement().getZ(),1e-5);
        assertEquals(1,crossing.movement().getY(),1e-4);
        assertTrue(crossing.onGround());
    }
    @Test void tallWallStopsMotionEvenAtOuterEdge() {
        var wall=new BoundingBox(1.7,0,0,2.3,2,1);
        var probes=TransverseCollisionMover.boxes(0,0,-1.2,0,4.1,1.05,1.6);
        var result=TransverseCollisionMover.move(probes,new Vector(0,-.08,1),true,1,terrain(wall));
        assertTrue(result.movement().getZ()<.7);
        assertTrue(result.movement().getY()<.01);
    }
    @Test void diagonalFootprintCoversBothEndsWithoutLargeSquare() {
        for(float yaw:new float[]{0,45,90,135,180}) {
            var boxes=TransverseCollisionMover.boxes(0,0,0,yaw,4.1,1.05,1.6);
            double a=Math.toRadians(yaw), c=Math.cos(a),s=Math.sin(a);
            for(double side:new double[]{-1.9,-1,0,1,1.9}) {
                double x=c*side,z=s*side;
                assertTrue(boxes.stream().anyMatch(b->b.contains(x,.5,z)),"yaw "+yaw+" side "+side);
            }
            assertTrue(boxes.stream().allMatch(b->b.getWidthX()<1.2 && b.getWidthZ()<1.2));
        }
    }
    @Test void rotationSweepCannotSkipObstacleBetweenTwoClearEndpoints() {
        var obstacle=new BoundingBox(1.25,0,1.25,1.50,1.5,1.50);
        var collide=terrain(obstacle);
        assertTrue(TransverseCollisionMover.boxes(0,0,0,0,4.1,1.05,1.6).stream().noneMatch(collide));
        assertTrue(TransverseCollisionMover.boxes(0,0,0,90,4.1,1.05,1.6).stream().noneMatch(collide));
        assertFalse(TransverseCollisionMover.canRotate(0,0,0,0,90,4.1,1.05,1.6,collide));
        assertTrue(TransverseCollisionMover.canRotate(0,0,0,179,-179,4.1,1.05,1.6,terrain()));
    }
    @Test void rejectInvalidDimensionsAndMovement() {
        assertThrows(IllegalArgumentException.class,()->TransverseCollisionMover.boxes(0,0,0,Float.NaN,4,1,1));
        var boxes=TransverseCollisionMover.boxes(0,0,0,0,4,1,1);
        assertThrows(IllegalArgumentException.class,()->TransverseCollisionMover.move(boxes,new Vector(Double.NaN,0,0),true,1,terrain()));
    }
}
