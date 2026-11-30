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

Material TruckV1B_W1N5_Material {
 1.000000;1.000000;1.000000;1.000000;;
 9.999999;
 0.000000;0.000000;0.000000;;
 0.000000;0.000000;0.000000;;

 TextureFilename {
  "Saucer.png";
 }
}

Frame TruckV1B_W1N5 {
 

 FrameTransformMatrix {
  1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000,0.000000,0.000000,0.000000,0.000000,1.000000;;
 }

 Mesh TruckV1B_W1N5 {
  10;
  -0.500000;2.044433;0.496269;,
  -0.493936;2.043581;0.500000;,
  -0.500000;2.045206;0.500000;,
  -0.500000;2.035109;0.500000;,
  -0.500000;1.761682;0.468268;,
  -0.448822;1.754489;0.500000;,
  -0.500000;1.903667;0.500000;,
  -0.500000;1.704262;0.490914;,
  -0.478584;1.711882;0.500000;,
  -0.500000;1.681224;0.500000;;
  6;
  3;0,2,1;,
  3;1,3,0;,
  3;4,6,5;,
  3;5,7,4;,
  3;5,8,7;,
  3;8,9,7;;

  MeshNormals {
   10;
   0.489890;0.621101;-0.611752;,
   0.491345;0.620869;-0.610820;,
   0.483409;0.638261;-0.599115;,
   0.523328;0.488187;-0.698427;,
   0.545511;-0.076667;-0.834590;,
   0.561831;-0.078960;-0.823475;,
   0.560795;0.085623;-0.823515;,
   0.540773;-0.142240;-0.829055;,
   0.548665;-0.131095;-0.825700;,
   0.537947;-0.168504;-0.825966;;
   6;
   3;0,2,1;,
   3;1,3,0;,
   3;4,6,5;,
   3;5,7,4;,
   3;5,8,7;,
   3;8,9,7;;
  }

  MeshMaterialList {
   1;
   6;
   0,
   0,
   0,
   0,
   0,
   0;
   { TruckV1B_W1N5_Material }
  }

  MeshTextureCoords c1 {
   10;
   0.771353;0.799890;,
   0.771344;0.799915;,
   0.771204;0.798372;,
   0.771677;0.819232;,
   0.536641;0.562500;,
   0.520864;0.562500;,
   0.535945;0.524054;,
   0.532092;0.578048;,
   0.526332;0.575170;,
   0.529980;0.584286;;
  }
 }
}
