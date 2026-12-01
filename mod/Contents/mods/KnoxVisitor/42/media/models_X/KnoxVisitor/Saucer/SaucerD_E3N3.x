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

Material SaucerD_E3N3_Material {
 1.000000;1.000000;1.000000;1.000000;;
 9.999999;
 0.000000;0.000000;0.000000;;
 0.000000;0.000000;0.000000;;

 TextureFilename {
  "Saucer.png";
 }
}

Frame SaucerD_E3N3 {
 

 FrameTransformMatrix {
  1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000;;
 }

 Mesh SaucerD_E3N3 {
  14;
  0.500000;1.308216;0.190917;,
  0.292604;1.122000;-0.016479;,
  0.500000;1.153720;-0.016479;,
  0.500000;1.468020;0.383521;,
  0.292604;1.453881;0.383521;,
  0.500000;0.851115;-0.209083;,
  0.292604;0.493550;-0.416479;,
  0.500000;0.572063;-0.416479;,
  0.292604;0.398953;-0.500000;,
  0.500000;0.477466;-0.500000;,
  -0.107396;0.111095;-0.416479;,
  -0.107396;0.733664;-0.016479;,
  0.209083;0.403608;-0.500000;,
  -0.107396;0.101011;-0.500000;;
  13;
  3;0,2,1;,
  3;3,1,4;,
  3;3,0,1;,
  3;5,7,6;,
  3;2,6,1;,
  3;2,5,6;,
  3;7,8,6;,
  3;7,9,8;,
  3;1,6,10;,
  3;1,10,11;,
  3;6,8,12;,
  3;6,13,10;,
  3;6,12,13;;

  MeshNormals {
   14;
   -0.164369;0.717385;-0.677009;,
   -0.275718;0.599117;-0.751690;,
   -0.183304;0.641825;-0.744621;,
   -0.054425;0.788706;-0.612357;,
   -0.052396;0.768537;-0.637656;,
   -0.190332;0.656548;-0.729875;,
   -0.290176;0.629309;-0.720950;,
   -0.241041;0.617940;-0.748365;,
   -0.245913;0.630698;-0.736035;,
   -0.196047;0.617696;-0.761589;,
   -0.546188;0.568331;-0.615368;,
   -0.464683;0.478640;-0.744965;,
   -0.306071;0.667717;-0.678582;,
   -0.510807;0.620123;-0.595419;;
   13;
   3;0,2,1;,
   3;3,1,4;,
   3;3,0,1;,
   3;5,7,6;,
   3;2,6,1;,
   3;2,5,6;,
   3;7,8,6;,
   3;7,9,8;,
   3;1,6,10;,
   3;1,10,11;,
   3;6,8,12;,
   3;6,13,10;,
   3;6,12,13;;
  }

  MeshMaterialList {
   1;
   13;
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
   { SaucerD_E3N3_Material }
  }

  MeshTextureCoords c1 {
   14;
   0.621767;0.939509;,
   0.634915;0.945100;,
   0.634915;0.939509;,
   0.609557;0.939509;,
   0.609557;0.945100;,
   0.647125;0.939509;,
   0.660272;0.945100;,
   0.660272;0.939509;,
   0.665567;0.945100;,
   0.665567;0.939509;,
   0.660272;0.955885;,
   0.634915;0.955885;,
   0.665567;0.947352;,
   0.665567;0.955885;;
  }
 }
}
