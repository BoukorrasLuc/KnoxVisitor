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

Material TruckV1B_W1S1_Material {
 1.000000;1.000000;1.000000;1.000000;;
 9.999999;
 0.000000;0.000000;0.000000;;
 0.000000;0.000000;0.000000;;

 TextureFilename {
  "Saucer.png";
 }
}

Frame TruckV1B_W1S1 {
 

 FrameTransformMatrix {
  1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000;;
 }

 Mesh TruckV1B_W1S1 {
  12;
  -0.500000;2.047931;-0.500000;,
  -0.474354;2.040829;-0.500000;,
  -0.500000;2.044433;-0.482738;,
  -0.490857;2.016529;-0.500000;,
  -0.500000;2.019204;-0.493266;,
  -0.500000;2.002995;-0.500000;,
  -0.500000;1.974359;-0.500000;,
  -0.435411;1.784125;-0.500000;,
  -0.500000;1.833045;-0.468402;,
  -0.424172;1.751025;-0.500000;,
  -0.500000;1.761681;-0.452445;,
  -0.500000;1.641734;-0.500000;;
  8;
  3;0,2,1;,
  3;2,3,1;,
  3;2,4,3;,
  3;4,5,3;,
  3;6,8,7;,
  3;8,9,7;,
  3;8,10,9;,
  3;10,11,9;;

  MeshNormals {
   12;
   0.466850;0.695616;0.546048;,
   0.496258;0.620376;0.607340;,
   0.490004;0.621237;0.611524;,
   0.572529;0.185187;0.798696;,
   0.569399;0.209422;0.794939;,
   0.548230;-0.084288;0.832069;,
   0.563272;0.165351;0.809558;,
   0.570967;-0.043957;0.819795;,
   0.555486;0.004245;0.831515;,
   0.569569;-0.080048;0.818036;,
   0.545384;-0.076649;0.834674;,
   0.531631;-0.213791;0.819550;;
   8;
   3;0,2,1;,
   3;2,3,1;,
   3;2,4,3;,
   3;4,5,3;,
   3;6,8,7;,
   3;8,9,7;,
   3;8,10,9;,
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
   { TruckV1B_W1S1_Material }
  }

  MeshTextureCoords c1 {
   12;
   0.760622;0.793153;,
   0.759940;0.799996;,
   0.759901;0.799889;,
   0.759101;0.855462;,
   0.759130;0.852524;,
   0.758581;0.886197;,
   0.463600;0.504912;,
   0.483064;0.553965;,
   0.462891;0.543177;,
   0.486698;0.562500;,
   0.463252;0.562500;,
   0.474064;0.594979;;
  }
 }
}
