xof 0303txt 0032
template ColorRGBA {
 <35ff44e0-6c7c-11cf-8f52-0040333594a3>
 FLOAT red;
 FLOAT green;
 FLOAT blue;
 FLOAT alpha;
}

template ColorRGB {
 <d3e16e81-7835-11cf-8f52-0040333594a3>
 FLOAT red;
 FLOAT green;
 FLOAT blue;
}

template Material {
 <3d82ab4d-62da-11cf-ab39-0020af71e433>
 ColorRGBA faceColor;
 FLOAT power;
 ColorRGB specularColor;
 ColorRGB emissiveColor;
 [...]
}

template TextureFilename {
 <a42790e1-7810-11cf-8f52-0040333594a3>
 STRING filename;
}

template Frame {
 <3d82ab46-62da-11cf-ab39-0020af71e433>
 [...]
}

template Matrix4x4 {
 <f6f23f45-7686-11cf-8f52-0040333594a3>
 array FLOAT matrix[16];
}

template FrameTransformMatrix {
 <f6f23f41-7686-11cf-8f52-0040333594a3>
 Matrix4x4 frameMatrix;
}

template Vector {
 <3d82ab5e-62da-11cf-ab39-0020af71e433>
 FLOAT x;
 FLOAT y;
 FLOAT z;
}

template MeshFace {
 <3d82ab5f-62da-11cf-ab39-0020af71e433>
 DWORD nFaceVertexIndices;
 array DWORD faceVertexIndices[nFaceVertexIndices];
}

template Mesh {
 <3d82ab44-62da-11cf-ab39-0020af71e433>
 DWORD nVertices;
 array Vector vertices[nVertices];
 DWORD nFaces;
 array MeshFace faces[nFaces];
 [...]
}

template MeshNormals {
 <f6f23f43-7686-11cf-8f52-0040333594a3>
 DWORD nNormals;
 array Vector normals[nNormals];
 DWORD nFaceNormals;
 array MeshFace faceNormals[nFaceNormals];
}

template MeshMaterialList {
 <f6f23f42-7686-11cf-8f52-0040333594a3>
 DWORD nMaterials;
 DWORD nFaceIndexes;
 array DWORD faceIndexes[nFaceIndexes];
 [Material <3d82ab4d-62da-11cf-ab39-0020af71e433>]
}

template Coords2d {
 <f6f23f44-7686-11cf-8f52-0040333594a3>
 FLOAT u;
 FLOAT v;
}

template MeshTextureCoords {
 <f6f23f40-7686-11cf-8f52-0040333594a3>
 DWORD nTextureCoords;
 array Coords2d textureCoords[nTextureCoords];
}

Material TruckV1_E0N8_Material {
 1.000000;1.000000;1.000000;1.000000;;
 9.999999;
 0.000000;0.000000;0.000000;;
 0.000000;0.000000;0.000000;;

 TextureFilename {
  "TruckV1.png";
 }
}

Frame TruckV1_E0N8 {
 

 FrameTransformMatrix {
  1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000;;
 }

 Mesh TruckV1_E0N8 {
  14;
  0.500000;1.250000;0.007500;,
  -0.500000;1.250000;0.007500;,
  -0.500000;1.177637;0.007500;,
  0.500000;1.062252;0.007500;,
  -0.500000;0.950000;0.007500;,
  0.500000;0.950000;0.007500;,
  0.500000;0.950000;0.007500;,
  -0.500000;0.950000;0.007500;,
  -0.500000;0.950000;0.500000;,
  0.500000;0.950000;0.500000;,
  -0.500000;1.250000;0.007500;,
  0.500000;1.250000;0.007500;,
  0.500000;1.250000;0.500000;,
  -0.500000;1.250000;0.500000;;
  8;
  3;0,2,1;,
  3;0,3,2;,
  3;4,3,5;,
  3;4,2,3;,
  3;6,8,7;,
  3;6,9,8;,
  3;10,12,11;,
  3;10,13,12;;

  MeshNormals {
   14;
   0.000000;0.000000;-1.000000;,
   0.000000;0.000000;-1.000000;,
   0.000000;0.000000;-1.000000;,
   0.000000;0.000000;-1.000000;,
   0.000000;0.000000;-1.000000;,
   0.000000;0.000000;-1.000000;,
   0.000000;-1.000000;0.000000;,
   0.000000;-1.000000;0.000000;,
   0.000000;-1.000000;0.000000;,
   0.000000;-1.000000;0.000000;,
   0.000000;1.000000;0.000000;,
   0.000000;1.000000;0.000000;,
   0.000000;1.000000;0.000000;,
   0.000000;1.000000;0.000000;;
   8;
   3;0,2,1;,
   3;0,3,2;,
   3;4,3,5;,
   3;4,2,3;,
   3;6,8,7;,
   3;6,9,8;,
   3;10,12,11;,
   3;10,13,12;;
  }

  MeshMaterialList {
   1;
   8;
   0,
   0,
   0,
   0,
   0,
   0,
   0,
   0;
   { TruckV1_E0N8_Material }
  }

  MeshTextureCoords c1 {
   14;
   0.952982;0.313477;,
   0.905657;0.313477;,
   0.905657;0.319736;,
   0.952982;0.329716;,
   0.905657;0.339425;,
   0.952982;0.339425;,
   0.046875;0.996094;,
   0.046875;0.996094;,
   0.046875;0.996094;,
   0.046875;0.996094;,
   0.015625;0.785156;,
   0.015625;0.785156;,
   0.015625;0.785156;,
   0.015625;0.785156;;
  }
 }
}
