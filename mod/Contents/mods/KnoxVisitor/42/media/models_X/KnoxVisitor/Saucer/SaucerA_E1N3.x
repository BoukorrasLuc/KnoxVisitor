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

Material SaucerA_E1N3_Material {
 1.000000;1.000000;1.000000;1.000000;;
 9.999999;
 0.000000;0.000000;0.000000;;
 0.000000;0.000000;0.000000;;

 TextureFilename {
  "Saucer.png";
 }
}

Frame SaucerA_E1N3 {
 

 FrameTransformMatrix {
  1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000;;
 }

 Mesh SaucerA_E1N3 {
  12;
  0.289835;0.770972;0.500000;,
  0.272473;0.645199;0.471648;,
  0.395285;0.684542;0.500000;,
  0.480742;0.614499;0.500000;,
  -0.186599;0.794614;0.500000;,
  -0.200430;0.718000;0.482694;,
  0.019251;0.784399;0.500000;,
  -0.294317;0.733073;0.500000;,
  0.257296;0.555036;0.500000;,
  -0.207381;0.662429;0.500000;,
  0.094638;0.592628;0.500000;,
  -0.255192;0.701279;0.500000;;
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
   0.070080;0.095546;-0.992955;,
   0.048661;-0.048341;-0.997645;,
   0.095988;0.010319;-0.995329;,
   0.117303;-0.058585;-0.991367;,
   -0.092530;0.063455;-0.993686;,
   -0.106389;-0.024472;-0.994023;,
   -0.022807;0.077642;-0.996720;,
   -0.137445;-0.019569;-0.990316;,
   0.032245;-0.153547;-0.987615;,
   -0.116025;-0.088893;-0.989260;,
   -0.019187;-0.131368;-0.991148;,
   -0.127665;-0.050764;-0.990517;;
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
   { SaucerA_E1N3_Material }
  }

  MeshTextureCoords c1 {
   12;
   0.250000;0.528129;,
   0.250000;0.562500;,
   0.218862;0.547114;,
   0.194737;0.562500;,
   0.374512;0.541429;,
   0.374512;0.562500;,
   0.320238;0.535682;,
   0.399657;0.562500;,
   0.250000;0.587791;,
   0.374512;0.577987;,
   0.294239;0.584359;,
   0.388618;0.569470;;
  }
 }
}
