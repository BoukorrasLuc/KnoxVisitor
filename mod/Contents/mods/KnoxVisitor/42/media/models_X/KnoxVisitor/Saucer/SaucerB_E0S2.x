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

Material SaucerB_E0S2_Material {
 1.000000;1.000000;1.000000;1.000000;;
 9.999999;
 0.000000;0.000000;0.000000;;
 0.000000;0.000000;0.000000;;

 TextureFilename {
  "Saucer.png";
 }
}

Frame SaucerB_E0S2 {
 

 FrameTransformMatrix {
  1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000;;
 }

 Mesh SaucerB_E0S2 {
  12;
  0.298317;0.635451;-0.500000;,
  0.284007;0.636126;-0.497105;,
  0.274501;0.638110;-0.500000;,
  0.484301;0.615008;-0.500000;,
  0.406764;0.610236;-0.453307;,
  0.371859;0.627627;-0.500000;,
  0.274501;0.638110;-0.500000;,
  0.284007;0.636126;-0.497105;,
  0.298317;0.635451;-0.500000;,
  0.371859;0.627627;-0.500000;,
  0.406764;0.610236;-0.453307;,
  0.484301;0.615008;-0.500000;;
  4;
  3;0,2,1;,
  3;3,5,4;,
  3;6,8,7;,
  3;9,11,10;;

  MeshNormals {
   12;
   0.105764;0.947422;0.302003;,
   0.105764;0.947422;0.302003;,
   0.105764;0.947422;0.302003;,
   0.107204;0.955265;0.275638;,
   0.107204;0.955265;0.275638;,
   0.107204;0.955265;0.275638;,
   -0.105764;-0.947422;-0.302003;,
   -0.105764;-0.947422;-0.302003;,
   -0.105764;-0.947422;-0.302003;,
   -0.107204;-0.955265;-0.275638;,
   -0.107204;-0.955265;-0.275638;,
   -0.107204;-0.955265;-0.275638;;
   4;
   3;0,2,1;,
   3;3,5,4;,
   3;6,8,7;,
   3;9,11,10;;
  }

  MeshMaterialList {
   1;
   4;
   0,
   0,
   0,
   0;
   { SaucerB_E0S2_Material }
  }

  MeshTextureCoords c1 {
   12;
   0.950294;0.760273;,
   0.950294;0.760273;,
   0.950294;0.760273;,
   0.950541;0.759323;,
   0.950541;0.759323;,
   0.950541;0.759323;,
   0.955956;0.989727;,
   0.955956;0.989727;,
   0.955956;0.989727;,
   0.955709;0.990677;,
   0.955709;0.990677;,
   0.955709;0.990677;;
  }
 }
}
