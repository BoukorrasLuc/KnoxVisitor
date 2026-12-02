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

Material SaucerA_E1S3_Material {
 1.000000;1.000000;1.000000;1.000000;;
 9.999999;
 0.000000;0.000000;0.000000;;
 0.000000;0.000000;0.000000;;

 TextureFilename {
  "Saucer.png";
 }
}

Frame SaucerA_E1S3 {
 

 FrameTransformMatrix {
  1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000;;
 }

 Mesh SaucerA_E1S3 {
  14;
  0.500000;0.629533;-0.466954;,
  0.474619;0.634991;-0.481467;,
  0.500000;0.636457;-0.468056;,
  0.468479;0.603913;-0.479822;,
  0.477002;0.601654;-0.500000;,
  0.481296;0.626306;-0.500000;,
  0.474619;0.634991;-0.481467;,
  0.474619;0.634991;-0.481467;,
  0.481296;0.626306;-0.500000;,
  0.500000;0.623324;-0.500000;,
  0.500000;0.636457;-0.468056;,
  0.500000;0.605736;-0.463166;,
  0.468479;0.603913;-0.479822;,
  0.475748;0.594456;-0.500000;;
  8;
  3;0,2,1;,
  3;3,5,4;,
  3;3,6,5;,
  3;7,9,8;,
  3;7,10,9;,
  3;11,1,12;,
  3;11,0,1;,
  3;3,4,13;;

  MeshNormals {
   14;
   -0.475200;0.140320;0.868617;,
   -0.468930;0.138815;0.872258;,
   -0.477208;0.140802;0.867437;,
   -0.903283;0.157335;-0.399155;,
   -0.902396;0.156933;-0.401316;,
   -0.902453;0.156961;-0.401176;,
   -0.903283;0.157338;-0.399154;,
   0.145915;0.914980;-0.376191;,
   0.145915;0.914980;-0.376191;,
   0.145915;0.914980;-0.376191;,
   0.145915;0.914980;-0.376191;,
   -0.476312;0.140586;0.867965;,
   -0.468931;0.138815;0.872258;,
   -0.902021;0.156765;-0.402223;;
   8;
   3;0,2,1;,
   3;3,5,4;,
   3;3,6,5;,
   3;7,9,8;,
   3;7,10,9;,
   3;11,1,12;,
   3;11,0,1;,
   3;3,4,13;;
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
   { SaucerA_E1S3_Material }
  }

  MeshTextureCoords c1 {
   14;
   0.219904;0.546907;,
   0.218384;0.545198;,
   0.219421;0.547147;,
   0.422498;0.189828;,
   0.421997;0.188298;,
   0.420249;0.188970;,
   0.420241;0.190556;,
   0.170540;0.535401;,
   0.170035;0.534671;,
   0.169248;0.534813;,
   0.169635;0.536159;,
   0.221564;0.546081;,
   0.220277;0.543661;,
   0.422507;0.188101;;
  }
 }
}
