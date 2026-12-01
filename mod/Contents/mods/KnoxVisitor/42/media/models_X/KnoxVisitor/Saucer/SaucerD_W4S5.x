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

Material SaucerD_W4S5_Material {
 1.000000;1.000000;1.000000;1.000000;;
 9.999999;
 0.000000;0.000000;0.000000;;
 0.000000;0.000000;0.000000;;

 TextureFilename {
  "Saucer.png";
 }
}

Frame SaucerD_W4S5 {
 

 FrameTransformMatrix {
  1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000;;
 }

 Mesh SaucerD_W4S5 {
  15;
  0.092604;0.047264;-0.016479;,
  -0.307396;0.775689;-0.416479;,
  0.092604;0.049042;-0.416479;,
  -0.307396;0.323799;-0.016479;,
  0.009083;0.208791;-0.500000;,
  0.092604;0.083029;-0.500000;,
  -0.307396;0.783713;-0.500000;,
  -0.307396;0.062707;0.383521;,
  -0.500000;0.459046;0.190917;,
  -0.500000;0.594419;-0.016479;,
  -0.500000;0.290640;0.383521;,
  -0.500000;0.649432;-0.209083;,
  -0.500000;0.883732;-0.416479;,
  -0.390917;0.830399;-0.500000;,
  -0.500000;0.891590;-0.500000;;
  14;
  3;0,2,1;,
  3;0,1,3;,
  3;2,5,4;,
  3;2,6,1;,
  3;2,4,6;,
  3;7,9,8;,
  3;7,3,9;,
  3;7,8,10;,
  3;3,12,11;,
  3;3,1,12;,
  3;3,11,9;,
  3;1,6,13;,
  3;1,14,12;,
  3;1,13,14;;

  MeshNormals {
   15;
   0.737118;0.587824;0.333346;,
   0.677520;0.676903;0.287697;,
   0.860491;0.502330;0.084967;,
   0.621473;0.611924;0.489204;,
   0.836921;0.540700;0.084891;,
   0.849675;0.517766;0.099852;,
   0.691489;0.679255;0.245875;,
   0.717027;0.554013;0.423014;,
   0.672423;0.624651;0.397063;,
   0.621835;0.653919;0.430943;,
   0.669665;0.606192;0.429045;,
   0.573854;0.718500;0.393001;,
   0.599434;0.747818;0.285389;,
   0.638305;0.730237;0.243560;,
   0.592194;0.768766;0.241465;;
   14;
   3;0,2,1;,
   3;0,1,3;,
   3;2,5,4;,
   3;2,6,1;,
   3;2,4,6;,
   3;7,9,8;,
   3;7,3,9;,
   3;7,8,10;,
   3;3,12,11;,
   3;3,1,12;,
   3;3,11,9;,
   3;1,6,13;,
   3;1,14,12;,
   3;1,13,14;;
  }

  MeshMaterialList {
   1;
   14;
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
   { SaucerD_W4S5_Material }
  }

  MeshTextureCoords c1 {
   15;
   0.127764;0.761761;,
   0.153122;0.772546;,
   0.153122;0.761761;,
   0.127764;0.772546;,
   0.158417;0.764013;,
   0.158417;0.761761;,
   0.158417;0.772546;,
   0.102407;0.772546;,
   0.114617;0.777739;,
   0.127764;0.777739;,
   0.102407;0.777739;,
   0.139974;0.777739;,
   0.153122;0.777739;,
   0.158417;0.774798;,
   0.158417;0.777739;;
  }
 }
}
