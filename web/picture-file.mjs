export async function checkedPicture(selected) {
  // Check the signature as well as the browser's MIME hint before linking a local file.
  const bytes=new Uint8Array(await selected.slice(0,12).arrayBuffer());
  const magic=String.fromCharCode(...bytes);
  const type=magic.startsWith("\x89PNG\r\n\x1a\n")?"image/png":
    magic.startsWith("\xff\xd8\xff")?"image/jpeg":
    magic.startsWith("RIFF")&&magic.slice(8)==="WEBP"?"image/webp":"";
  if(type!==selected.type)throw Error("Unexpected image format");
  return new Blob([selected],{type});
}
