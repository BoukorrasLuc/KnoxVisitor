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

Material SaucerD_E0S1_Material {
 1.000000;1.000000;1.000000;1.000000;;
 9.999999;
 0.000000;0.000000;0.000000;;
 0.000000;0.000000;0.000000;;

 TextureFilename {
  "Saucer.png";
 }
}

Frame SaucerD_E0S1 {
 

 FrameTransformMatrix {
  1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000;;
 }

 Mesh SaucerD_E0S1 {
  12;
  -0.367631;0.022084;-0.500000;,
  -0.323186;0.027541;-0.492908;,
  -0.336545;0.025901;-0.500000;,
  -0.323186;0.027541;-0.500000;,
  -0.373146;0.067002;-0.500000;,
  -0.328701;0.072459;-0.492908;,
  -0.371340;0.052297;-0.500000;,
  -0.328701;0.072459;-0.500000;,
  -0.278741;0.032998;-0.500000;,
  -0.284256;0.077916;-0.500000;,
  -0.280547;0.047703;-0.500000;,
  -0.315342;0.074099;-0.500000;;
  12;
  3;0,2,1;,
  3;2,3,1;,
  3;4,6,5;,
  3;6,1,5;,
  3;6,0,1;,
  3;7,4,5;,
  3;3,8,1;,
  3;1,9,5;,
  3;1,10,9;,
  3;1,8,10;,
  3;5,11,7;,
  3;5,9,11;;

  MeshNormals {
   12;
   0.049776;-0.697284;0.715065;,
   0.122270;-0.684445;0.718739;,
   0.161430;-0.758911;0.630868;,
   0.142806;-0.802234;0.579679;,
   -0.194928;0.679462;0.707344;,
   -0.122270;0.684445;0.718739;,
   -0.152232;0.301013;0.941391;,
   -0.142806;0.802234;0.579679;,
   0.194928;-0.679462;0.707344;,
   -0.049776;0.697284;0.715065;,
   0.152232;-0.301013;0.941391;,
   -0.161430;0.758911;0.630868;;
   12;
   3;0,2,1;,
   3;2,3,1;,
   3;4,6,5;,
   3;6,1,5;,
   3;6,0,1;,
   3;7,4,5;,
   3;3,8,1;,
   3;1,9,5;,
   3;1,10,9;,
   3;1,8,10;,
   3;5,11,7;,
   3;5,9,11;;
  }

  MeshMaterialList {
   1;
   12;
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
   { SaucerD_E0S1_Material }
  }

  MeshTextureCoords c1 {
   12;
   0.758959;0.958964;,
   0.758887;0.957882;,
   0.760292;0.957875;,
   0.760962;0.958364;,
   0.759031;0.793182;,
   0.758887;0.792118;,
   0.758959;0.847468;,
   0.760962;0.791636;,
   0.759031;0.956818;,
   0.758959;0.791036;,
   0.758959;0.902532;,
   0.760292;0.792125;;
  }
 }
}
