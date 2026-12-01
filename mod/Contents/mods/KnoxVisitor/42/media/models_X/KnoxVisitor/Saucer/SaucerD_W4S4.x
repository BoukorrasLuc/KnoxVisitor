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

Material SaucerD_W4S4_Material {
 1.000000;1.000000;1.000000;1.000000;;
 9.999999;
 0.000000;0.000000;0.000000;;
 0.000000;0.000000;0.000000;;

 TextureFilename {
  "Saucer.png";
 }
}

Frame SaucerD_W4S4 {
 

 FrameTransformMatrix {
  1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000;;
 }

 Mesh SaucerD_W4S4 {
  18;
  0.009083;0.208791;0.500000;,
  -0.307396;0.814116;0.183521;,
  0.092604;0.211812;0.183521;,
  0.092604;0.083029;0.500000;,
  -0.307396;0.783713;0.500000;,
  -0.307396;0.833526;-0.216479;,
  0.092604;0.355465;-0.216479;,
  -0.190917;0.702823;-0.500000;,
  0.092604;0.360407;-0.500000;,
  -0.307396;0.842033;-0.500000;,
  -0.390917;0.830399;0.500000;,
  -0.500000;0.901853;0.390917;,
  -0.500000;0.921777;0.183521;,
  -0.500000;0.891590;0.500000;,
  -0.500000;0.929627;-0.009083;,
  -0.500000;0.939691;-0.216479;,
  -0.500000;0.930029;-0.409083;,
  -0.500000;0.932757;-0.500000;;
  18;
  3;0,2,1;,
  3;0,3,2;,
  3;4,0,1;,
  3;2,6,5;,
  3;2,5,1;,
  3;6,8,7;,
  3;6,9,5;,
  3;6,7,9;,
  3;10,12,11;,
  3;10,1,12;,
  3;10,4,1;,
  3;11,13,10;,
  3;1,15,14;,
  3;1,5,15;,
  3;1,14,12;,
  3;5,17,16;,
  3;5,9,17;,
  3;5,16,15;;

  MeshNormals {
   18;
   0.836921;0.540700;0.084891;,
   0.732126;0.676090;0.083031;,
   0.804236;0.573543;0.155733;,
   0.849675;0.517766;0.099852;,
   0.691489;0.679255;0.245875;,
   0.672575;0.737807;0.057307;,
   0.765172;0.637994;0.086463;,
   0.685925;0.727282;0.023806;,
   0.768608;0.639639;0.010150;,
   0.656711;0.753989;0.015235;,
   0.638305;0.730237;0.243560;,
   0.580350;0.793554;0.182938;,
   0.606927;0.791295;0.074102;,
   0.592194;0.768766;0.241465;,
   0.610608;0.790609;0.045766;,
   0.575201;0.817387;0.031991;,
   0.563876;0.825537;0.023090;,
   0.558079;0.829733;0.009520;;
   18;
   3;0,2,1;,
   3;0,3,2;,
   3;4,0,1;,
   3;2,6,5;,
   3;2,5,1;,
   3;6,8,7;,
   3;6,9,5;,
   3;6,7,9;,
   3;10,12,11;,
   3;10,1,12;,
   3;10,4,1;,
   3;11,13,10;,
   3;1,15,14;,
   3;1,5,15;,
   3;1,14,12;,
   3;5,17,16;,
   3;5,9,17;,
   3;5,16,15;;
  }

  MeshMaterialList {
   1;
   18;
   0,
   0,
   0,
   0,
   0,
   0,
   0,
   0,
   0,
   0,
   0,
   0,
   0,
   0,
   0,
   0,
   0,
   0;
   { SaucerD_W4S4_Material }
  }

  MeshTextureCoords c1 {
   18;
   0.158417;0.764013;,
   0.178479;0.772546;,
   0.178479;0.761761;,
   0.158417;0.761761;,
   0.158417;0.772546;,
   0.203837;0.772546;,
   0.203837;0.761761;,
   0.221810;0.769405;,
   0.221810;0.761761;,
   0.221810;0.772546;,
   0.158417;0.774798;,
   0.165332;0.777739;,
   0.178479;0.777739;,
   0.158417;0.777739;,
   0.190689;0.777739;,
   0.203837;0.777739;,
   0.216047;0.777739;,
   0.221810;0.777739;;
  }
 }
}
