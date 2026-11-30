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

Material TruckV1B_E2N4_Material {
 1.000000;1.000000;1.000000;1.000000;;
 9.999999;
 0.000000;0.000000;0.000000;;
 0.000000;0.000000;0.000000;;

 TextureFilename {
  "Saucer.png";
 }
}

Frame TruckV1B_E2N4 {
 

 FrameTransformMatrix {
  1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000;;
 }

 Mesh TruckV1B_E2N4 {
  10;
  0.500000;1.659028;-0.298128;,
  0.440525;1.667387;-0.341763;,
  0.500000;2.090573;-0.341763;,
  0.410265;1.671640;-0.435809;,
  0.482635;2.186579;-0.435809;,
  0.500000;2.184138;-0.381840;,
  0.430919;1.668737;-0.500000;,
  0.480315;2.020208;-0.500000;,
  0.500000;2.160274;-0.500000;,
  0.500000;2.184138;-0.489778;;
  8;
  3;0,2,1;,
  3;1,4,3;,
  3;1,5,4;,
  3;1,2,5;,
  3;3,7,6;,
  3;3,8,7;,
  3;3,9,8;,
  3;3,4,9;;

  MeshNormals {
   10;
   -0.445650;0.062632;0.893014;,
   -0.801144;0.112593;0.587785;,
   -0.801144;0.112593;0.587785;,
   -0.990268;0.139173;0.000000;,
   -0.990268;0.139173;0.000000;,
   -0.926047;0.130147;0.354257;,
   -0.899195;0.126373;-0.418901;,
   -0.899195;0.126373;-0.418901;,
   -0.899195;0.126373;-0.418901;,
   -0.925160;0.130022;-0.356614;;
   8;
   3;0,2,1;,
   3;1,4,3;,
   3;1,5,4;,
   3;1,2,5;,
   3;3,7,6;,
   3;3,8,7;,
   3;3,9,8;,
   3;3,4,9;;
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
   { TruckV1B_E2N4_Material }
  }

  MeshTextureCoords c1 {
   10;
   0.979246;0.750977;,
   0.981445;0.750977;,
   0.981445;0.954826;,
   0.984375;0.750977;,
   0.984375;0.999023;,
   0.982694;0.999023;,
   0.986375;0.750977;,
   0.986375;0.920281;,
   0.986375;0.987750;,
   0.986056;0.999023;;
  }
 }
}
