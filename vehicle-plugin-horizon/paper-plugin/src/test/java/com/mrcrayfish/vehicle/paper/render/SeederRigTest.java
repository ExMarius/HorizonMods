package com.mrcrayfish.vehicle.paper.render;

import org.joml.Quaternionf;
import org.joml.Vector3f;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class SeederRigTest {
    @Test void eachAnimationUsesOnlyItsOwnBone() {
        Vector3f v=new Vector3f(0,0,-1);
        Vector3f drawbar=SeederRig.animation("bara_articulata",15,30).transform(new Vector3f(v));
        assertEquals(.5,drawbar.y,1e-6);
        Vector3f body=SeederRig.animation("cadru_si_buncar",15,30).transform(new Vector3f(v));
        assertEquals(v,body);
        Quaternionf w=SeederRig.animation("roata_stanga",15,30);
        assertEquals(Math.sin(Math.toRadians(7.5)),w.x,1e-6);
        assertEquals(45,SeederParts.PARTS.size());
    }
}
