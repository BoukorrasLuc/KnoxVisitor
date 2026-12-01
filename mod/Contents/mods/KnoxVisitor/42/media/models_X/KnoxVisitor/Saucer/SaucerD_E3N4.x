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

Material SaucerD_E3N4_Material {
 1.000000;1.000000;1.000000;1.000000;;
 9.999999;
 0.000000;0.000000;0.000000;;
 0.000000;0.000000;0.000000;;

 TextureFilename {
  "Saucer.png";
 }
}

Frame SaucerD_E3N4 {
 

 FrameTransformMatrix {
  1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000;;
 }

 Mesh SaucerD_E3N4 {
  8;
  0.500000;0.353917;0.390917;,
  0.292604;0.040504;0.183521;,
  0.500000;0.046690;0.183521;,
  0.292604;0.398953;0.500000;,
  0.500000;0.477466;0.500000;,
  0.209083;0.403608;0.500000;,
  -0.107396;0.062799;0.183521;,
  -0.107396;0.101011;0.500000;;
  6;
  3;0,2,1;,
  3;3,0,1;,
  3;3,4,0;,
  3;5,1,6;,
  3;5,3,1;,
  3;7,5,6;;

  MeshNormals {
   8;
   -0.136519;0.615288;-0.776391;,
   -0.073278;0.623362;-0.778492;,
   -0.108891;0.575233;-0.810709;,
   -0.245913;0.630698;-0.736035;,
   -0.196047;0.617696;-0.761589;,
   -0.306071;0.667717;-0.678582;,
   -0.356426;0.791707;-0.496145;,
   -0.510807;0.620123;-0.595419;;
   6;
   3;0,2,1;,
   3;3,0,1;,
   3;3,4,0;,
   3;5,1,6;,
   3;5,3,1;,
   3;7,5,6;;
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
   { SaucerD_E3N4_Material }
  }

  MeshTextureCoords c1 {
   8;
   0.672482;0.939509;,
   0.685630;0.945100;,
   0.685630;0.939509;,
   0.665567;0.945100;,
   0.665567;0.939509;,
   0.665567;0.947352;,
   0.685630;0.955885;,
   0.665567;0.955885;;
  }
 }
}
