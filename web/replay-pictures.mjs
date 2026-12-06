import {checkedPicture} from "./picture-file.mjs";

document.querySelector("#local-help").hidden=false;
for(const slot of document.querySelectorAll(".local-slot")){
  const file=slot.querySelector("input"), link=slot.querySelector("a"),
    remove=slot.querySelector("button"), status=slot.querySelector('[role="status"]');
  let version=0, active;
  slot.hidden=false;
  function clear(){
    if(active)URL.revokeObjectURL(active);
    active=null;
    link.removeAttribute("href");
    link.replaceChildren();
    remove.hidden=link.hidden=true;
    status.textContent="";
  }
  remove.onclick=()=>{version++;clear();file.focus();};
  file.onchange=async()=>{
    const selected=file.files[0];
    file.value="";
    if(!selected)return;
    const ticket=++version;
    if(!["image/jpeg","image/png","image/webp"].includes(selected.type)||selected.size>12*1024*1024){
      status.textContent="Choose a PNG, JPEG or WebP up to 12 MiB.";
      return;
    }
    let url;
    try{
      url=URL.createObjectURL(await checkedPicture(selected));
      const image=new Image();
      image.alt="Open your picture for "+slot.closest("article").querySelector("h3").textContent;
      image.src=url;
      await image.decode();
      if(ticket!==version)return;
      clear();
      active=url;
      url=null;
      link.href=active;
      link.append(image);
      remove.hidden=link.hidden=false;
      status.textContent="Your picture · "+selected.name;
    }catch{
      if(ticket===version)status.textContent="Could not read that picture.";
    }finally{
      if(url)URL.revokeObjectURL(url);
    }
  };
}
