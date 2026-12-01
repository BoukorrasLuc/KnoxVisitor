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

Material SaucerD_W2S5_Material {
 1.000000;1.000000;1.000000;1.000000;;
 9.999999;
 0.000000;0.000000;0.000000;;
 0.000000;0.000000;0.000000;;

 TextureFilename {
  "Saucer.png";
 }
}

Frame SaucerD_W2S5 {
 

 FrameTransformMatrix {
  1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000;;
 }

 Mesh SaucerD_W2S5 {
  10;
  0.500000;1.308025;-0.409083;,
  0.492604;1.312344;-0.416479;,
  0.500000;1.309378;-0.416479;,
  0.500000;1.234326;-0.016479;,
  0.492604;1.237256;-0.016479;,
  0.492604;1.322062;-0.500000;,
  0.500000;1.319096;-0.500000;,
  0.409083;1.363686;-0.500000;,
  0.092604;1.452176;-0.416479;,
  0.092604;1.474321;-0.500000;;
  8;
  3;0,2,1;,
  3;3,1,4;,
  3;3,0,1;,
  3;2,5,1;,
  3;2,6,5;,
  3;1,5,7;,
  3;1,9,8;,
  3;1,7,9;;

  MeshNormals {
   10;
   0.376051;0.912520;0.160913;,
   0.373947;0.913768;0.158721;,
   0.373786;0.913803;0.158900;,
   0.365182;0.914555;0.173874;,
   0.362877;0.915840;0.171922;,
   0.384559;0.910053;0.154653;,
   0.384399;0.910090;0.154832;,
   0.399084;0.902181;0.163713;,
   0.320122;0.915736;0.242796;,
   0.356998;0.905169;0.230697;;
   8;
   3;0,2,1;,
   3;3,1,4;,
   3;3,0,1;,
   3;2,5,1;,
   3;2,6,5;,
   3;1,5,7;,
   3;1,9,8;,
   3;1,7,9;;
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
   { SaucerD_W2S5_Material }
  }

  MeshTextureCoords c1 {
   10;
   0.152653;0.804701;,
   0.153122;0.804900;,
   0.153122;0.804701;,
   0.127764;0.804701;,
   0.127764;0.804900;,
   0.158417;0.804900;,
   0.158417;0.804701;,
   0.158417;0.807152;,
   0.153122;0.815684;,
   0.158417;0.815684;;
  }
 }
}
