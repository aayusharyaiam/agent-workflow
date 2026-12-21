import React from 'react';
import { Physics, RigidBody } from '@react-three/rapier';

export default function FallingBox() {
  return (
    <Physics colliders={false} timeStep={1 / 60}>
      <RigidBody colliders="cuboid" position={[2, 2, 0]}>
        <mesh>
          <boxGeometry args={[0.65, 0.65, 0.65]} />
          <meshStandardMaterial color="#fcb965" />
        </mesh>
      </RigidBody>
      <RigidBody type="fixed" colliders="cuboid" position={[0, -1.45, 0]}>
        <mesh>
          <boxGeometry args={[7, 0.2, 4]} />
          <meshStandardMaterial color="#263b49" />
        </mesh>
      </RigidBody>
    </Physics>
  );
}
