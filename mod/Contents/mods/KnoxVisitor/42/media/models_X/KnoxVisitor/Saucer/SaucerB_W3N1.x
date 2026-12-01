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

Material SaucerB_W3N1_Material {
 1.000000;1.000000;1.000000;1.000000;;
 9.999999;
 0.000000;0.000000;0.000000;;
 0.000000;0.000000;0.000000;;

 TextureFilename {
  "Saucer.png";
 }
}

Frame SaucerB_W3N1 {
 

 FrameTransformMatrix {
  1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000;;
 }

 Mesh SaucerB_W3N1 {
  12;
  -0.500000;0.593534;0.416261;,
  -0.423545;0.616927;0.500000;,
  -0.500000;0.645820;0.500000;,
  -0.500000;0.581979;0.431030;,
  -0.426676;0.613285;0.500000;,
  -0.500000;0.554275;0.466326;,
  -0.469246;0.563681;0.500000;,
  -0.474004;0.564405;0.500000;,
  -0.500000;0.555746;0.469839;,
  -0.500000;0.450650;0.486520;,
  -0.486951;0.465449;0.500000;,
  -0.500000;0.365720;0.500000;;
  8;
  3;0,2,1;,
  3;1,3,0;,
  3;1,4,3;,
  3;4,5,3;,
  3;4,6,5;,
  3;7,9,8;,
  3;7,10,9;,
  3;10,11,9;;

  MeshNormals {
   12;
   0.647674;0.370815;-0.665593;,
   0.665632;0.376138;-0.644557;,
   0.390751;0.738486;-0.549502;,
   0.733505;0.107470;-0.671134;,
   0.688380;0.320927;-0.650491;,
   0.699269;-0.573592;-0.426632;,
   0.708722;-0.570169;-0.415477;,
   0.781829;-0.094132;-0.616346;,
   0.773588;-0.096952;-0.626228;,
   0.773134;-0.212188;-0.597695;,
   0.777842;-0.199452;-0.595971;,
   0.765202;-0.303408;-0.567811;;
   8;
   3;0,2,1;,
   3;1,3,0;,
   3;1,4,3;,
   3;4,5,3;,
   3;4,6,5;,
   3;7,9,8;,
   3;7,10,9;,
   3;10,11,9;;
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
   { SaucerB_W3N1_Material }
  }

  MeshTextureCoords c1 {
   12;
   0.771856;0.830158;,
   0.771666;0.829469;,
   0.770630;0.788206;,
   0.771252;0.863983;,
   0.771533;0.837352;,
   0.769617;0.944315;,
   0.769515;0.943948;,
   0.293762;0.500977;,
   0.304576;0.500977;,
   0.306659;0.528973;,
   0.301023;0.526188;,
   0.309209;0.551597;;
  }
 }
}
