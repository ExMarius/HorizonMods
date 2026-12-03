package com.mrcrayfish.vehicle.paper.runtime;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class SeederHitchKinematicsTest {
    @Test void pinFollowsAtStepsAndManyHeadings() {
        for (float yaw : new float[]{0,45,90,180,-90}) for (double delta : new double[]{-1,0,1}) {
            double a=Math.toRadians(yaw), hx=4-Math.sin(a)*1.3, hz=-7+Math.cos(a)*1.3;
            double hy=SeederHitchKinematics.PIVOT_Y+delta;
            var r=SeederHitchKinematics.solve(4,-7,yaw,0,hx,hy,hz);
            assertNotNull(r);
            double pitch=Math.toRadians(r.pitch()), heading=Math.toRadians(r.yaw());
            double forward=SeederHitchKinematics.BAR_FORWARD*Math.cos(pitch)
                    -SeederHitchKinematics.BAR_HEIGHT*Math.sin(pitch);
            double radius=forward+SeederHitchKinematics.PIVOT_FORWARD;
            assertEquals(hx,r.x()-Math.sin(heading)*radius,1e-6);
            assertEquals(hz,r.z()+Math.cos(heading)*radius,1e-6);
            assertEquals(hy,SeederHitchKinematics.PIVOT_Y
                    +SeederHitchKinematics.BAR_FORWARD*Math.sin(pitch)
                    +SeederHitchKinematics.BAR_HEIGHT*Math.cos(pitch),1e-6);
        }
    }
    @Test void unreachableAndNonFiniteReturnNoPose() {
        assertNull(SeederHitchKinematics.solve(0,0,0,0,0,5,1));
        assertNull(SeederHitchKinematics.solve(0,0,0,0,0,Double.NaN,1));
        assertNull(SeederHitchKinematics.solve(0,0,Float.NaN,0,0,0,1));
    }
    @Test void changesInGroundHeightChangeOnlyRelativeSolution() {
        var a=SeederHitchKinematics.solve(0,0,0,0,0,.5,1.5);
        var b=SeederHitchKinematics.solve(0,0,0,2,0,2.5,1.5);
        assertNotNull(a);assertNotNull(b);assertEquals(a,b);
    }
}
