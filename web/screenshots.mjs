// Never send file names or image bytes to a service or put them in the page URL.
const story=document.querySelector("#wiki-story"), reset=document.querySelector("#restore-shots");
const slots=Array.from(document.querySelectorAll(".shots figure"),figure=>{
  const file=figure.querySelector("input"), title=figure.querySelector("h3"),
    link=figure.querySelector(".picture"), credit=figure.querySelector("figcaption"),
    status=figure.querySelector('[role="status"]');
  const original={title:title.textContent,href:link.getAttribute("href"),image:link.firstElementChild};
  let current=null, revision=0;
  function release(){
    if(current) URL.revokeObjectURL(current);
    current=null;
  }
  file.closest("label").hidden=false;
  file.onchange=async()=>{
    const selected=file.files[0];
    file.value="";
    if(!selected)return;
    const token=++revision;
    status.textContent="";
    if(!["image/jpeg","image/png","image/webp"].includes(selected.type)||selected.size>12*1024*1024){
      status.textContent="Choose a PNG, JPEG or WebP up to 12 MiB. The previous picture is still here.";
      return;
    }
    let url;
    try {
      // Check the signature as well as the browser's MIME hint before linking a local file.
      const bytes=new Uint8Array(await selected.slice(0,12).arrayBuffer());
      const magic=String.fromCharCode(...bytes);
      const type=magic.startsWith("\x89PNG\r\n\x1a\n")?"image/png":
        magic.startsWith("\xff\xd8\xff")?"image/jpeg":
        magic.startsWith("RIFF")&&magic.slice(8)==="WEBP"?"image/webp":"";
      if(type!==selected.type)throw Error("Unexpected image format");
      url=URL.createObjectURL(new Blob([selected],{type}));
      const image=new Image();
      image.alt="Open your screenshot at full size";
      image.src=url;
      await image.decode();
      if(token!==revision)return;
      release();
      current=url;
      url=null;
      link.href=current;
      link.replaceChildren(image);
      title.textContent="Your screenshot";
      credit.hidden=true;
      story.hidden=true;
      status.textContent="Showing "+selected.name+" on this device.";
    } catch {
      if(token===revision)status.textContent="Could not read that picture. Try another screenshot.";
    } finally {
      if(url)URL.revokeObjectURL(url);
    }
  };
  return ()=>{
    revision++;
    link.href=original.href;
    link.replaceChildren(original.image);
    title.textContent=original.title;
    credit.hidden=false;
    status.textContent="";
    file.value="";
    release();
  };
});
reset.hidden=false;
reset.onclick=()=>{for(const restore of slots)restore();story.hidden=false;};
