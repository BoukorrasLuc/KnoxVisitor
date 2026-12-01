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

Material TruckV1B_E2N1_Material {
 1.000000;1.000000;1.000000;1.000000;;
 9.999999;
 0.000000;0.000000;0.000000;;
 0.000000;0.000000;0.000000;;

 TextureFilename {
  "Saucer.png";
 }
}

Frame TruckV1B_E2N1 {
 

 FrameTransformMatrix {
  1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000;;
 }

 Mesh TruckV1B_E2N1 {
  11;
  0.500000;1.558046;0.248969;,
  0.496242;1.558574;0.246212;,
  0.500000;1.585314;0.246212;,
  0.465982;1.562827;0.152167;,
  0.500000;1.804878;0.152167;,
  0.500000;1.604908;0.237819;,
  0.496242;1.558574;0.058121;,
  0.500000;1.585314;0.058121;,
  0.500000;1.732100;0.120994;,
  0.500000;1.558046;0.055364;,
  0.500000;1.571063;0.056680;;
  9;
  3;0,2,1;,
  3;1,4,3;,
  3;1,5,4;,
  3;1,2,5;,
  3;3,7,6;,
  3;3,8,7;,
  3;3,4,8;,
  3;6,10,9;,
  3;6,7,10;;

  MeshNormals {
   11;
   -0.784456;0.110248;0.610307;,
   -0.801144;0.112593;0.587785;,
   -0.801144;0.112593;0.587785;,
   -0.990268;0.139173;0.000000;,
   -0.990268;0.139173;0.000000;,
   -0.831023;0.116792;0.543838;,
   -0.801144;0.112593;-0.587785;,
   -0.801144;0.112593;-0.587785;,
   -0.969518;0.136257;-0.203637;,
   -0.784456;0.110248;-0.610307;,
   -0.792537;0.111383;-0.599565;;
   9;
   3;0,2,1;,
   3;1,4,3;,
   3;1,5,4;,
   3;1,2,5;,
   3;3,7,6;,
   3;3,8,7;,
   3;3,4,8;,
   3;6,10,9;,
   3;6,7,10;;
  }

  MeshMaterialList {
   1;
   9;
   0,
   0,
   0,
   0,
   0,
   0,
   0,
   0,
   0;
   { TruckV1B_E2N1_Material }
  }

  MeshTextureCoords c1 {
   11;
   0.981306;0.750977;,
   0.981445;0.750977;,
   0.981445;0.763857;,
   0.984375;0.750977;,
   0.984375;0.867573;,
   0.981706;0.773113;,
   0.987305;0.750977;,
   0.987305;0.763857;,
   0.985346;0.833195;,
   0.987444;0.750977;,
   0.987378;0.757126;;
  }
 }
}
