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

Material TruckV1_E2S6_Material {
 1.000000;1.000000;1.000000;1.000000;;
 9.999999;
 0.000000;0.000000;0.000000;;
 0.000000;0.000000;0.000000;;

 TextureFilename {
  "TruckV1.png";
 }
}

Frame TruckV1_E2S6 {
 

 FrameTransformMatrix {
  1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000;;
 }

 Mesh TruckV1_E2S6 {
  10;
  0.500000;1.060000;0.492688;,
  -0.060706;1.060000;0.194555;,
  0.500000;2.063966;0.492688;,
  -0.060706;2.720000;0.194555;,
  0.500000;2.720000;0.492688;,
  -0.010706;1.060000;0.194555;,
  0.500000;1.060000;0.466102;,
  0.500000;1.974439;0.466102;,
  0.500000;2.720000;0.466102;,
  -0.010706;2.720000;0.194555;;
  6;
  3;0,2,1;,
  3;1,4,3;,
  3;1,2,4;,
  3;5,7,6;,
  3;8,5,9;,
  3;8,7,5;;

  MeshNormals {
   10;
   -0.469472;0.000000;0.882948;,
   -0.469472;0.000000;0.882948;,
   -0.469472;0.000000;0.882948;,
   -0.469472;0.000000;0.882948;,
   -0.469472;0.000000;0.882948;,
   0.469472;0.000000;-0.882948;,
   0.469472;0.000000;-0.882948;,
   0.469472;0.000000;-0.882948;,
   0.469472;0.000000;-0.882948;,
   0.469472;0.000000;-0.882948;;
   6;
   3;0,2,1;,
   3;1,4,3;,
   3;1,2,4;,
   3;5,7,6;,
   3;8,5,9;,
   3;8,7,5;;
  }

  MeshMaterialList {
   1;
   6;
   0,
   0,
   0,
   0,
   0,
   0;
   { TruckV1_E2S6_Material }
  }

  MeshTextureCoords c1 {
   10;
   0.343083;0.237236;,
   0.418387;0.237236;,
   0.343083;0.114970;,
   0.418387;0.035076;,
   0.343083;0.035076;,
   0.055153;0.890625;,
   0.055153;0.890625;,
   0.055153;0.890625;,
   0.055153;0.890625;,
   0.055153;0.890625;;
  }
 }
}
