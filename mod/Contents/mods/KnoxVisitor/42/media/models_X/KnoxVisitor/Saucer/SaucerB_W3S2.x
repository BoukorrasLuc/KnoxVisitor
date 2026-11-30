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

Material SaucerB_W3S2_Material {
 1.000000;1.000000;1.000000;1.000000;;
 9.999999;
 0.000000;0.000000;0.000000;;
 0.000000;0.000000;0.000000;;

 TextureFilename {
  "Saucer.png";
 }
}

Frame SaucerB_W3S2 {
 

 FrameTransformMatrix {
  1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000;;
 }

 Mesh SaucerB_W3S2 {
  9;
  -0.323627;1.057781;-0.500000;,
  -0.375947;1.079165;-0.467932;,
  -0.364275;1.155813;-0.500000;,
  -0.473869;1.091593;-0.473866;,
  -0.464356;1.154059;-0.500000;,
  -0.379955;1.155538;-0.500000;,
  -0.500000;1.087473;-0.493225;,
  -0.500000;1.099922;-0.500000;,
  -0.474528;1.138610;-0.500000;;
  7;
  3;0,2,1;,
  3;1,4,3;,
  3;1,5,4;,
  3;1,2,5;,
  3;3,7,6;,
  3;3,8,7;,
  3;3,4,8;;

  MeshNormals {
   9;
   0.655396;0.204401;0.727101;,
   0.299559;0.329057;0.895537;,
   0.299559;0.329057;0.895537;,
   -0.312451;0.406737;0.858452;,
   -0.312451;0.406737;0.858452;,
   0.209017;0.350178;0.913065;,
   -0.499599;0.397986;0.769420;,
   -0.511955;0.396726;0.761912;,
   -0.369014;0.405984;0.836066;;
   7;
   3;0,2,1;,
   3;1,4,3;,
   3;1,5,4;,
   3;1,2,5;,
   3;3,7,6;,
   3;3,8,7;,
   3;3,4,8;;
  }

  MeshMaterialList {
   1;
   7;
   0,
   0,
   0,
   0,
   0,
   0,
   0;
   { SaucerB_W3S2_Material }
  }

  MeshTextureCoords c1 {
   9;
   0.979520;0.750977;,
   0.981445;0.750977;,
   0.981445;0.790999;,
   0.984375;0.750977;,
   0.984375;0.783594;,
   0.981904;0.789839;,
   0.985346;0.750977;,
   0.985418;0.757637;,
   0.984673;0.776186;;
  }
 }
}
