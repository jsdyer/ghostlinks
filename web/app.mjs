import { addressKey, availableURL, captureLabel, normalizeAddress, parseIndex, closestCapture, dateDifference, waybackCalendar } from "./model.mjs";

const byId = id => document.getElementById(id);
const urlInput = byId("target");
const caseList = byId("cases");
let currentAddress = "";
let cases = [];
let selected = "";
let collectionDate = "";
let imported = [];
let visibleIndex = 25;
let inflight;

function node(tag, text, className) {
  const element = document.createElement(tag);
  if (text !== undefined) element.textContent = text;
  if (className) element.className = className;
  return element;
}

function link(label, target) {
  const anchor = node("a",label);
  anchor.href = target;
  anchor.target = "_blank";
  anchor.rel = "noopener noreferrer";
  return anchor;
}

function lastCheckLabel(record) {
  if (record.checked.hops.length) return "Redirect observed";
  if (record.checked.status >= 400) return "HTTP error observed";
  if (record.checked.status) return "Direct response observed";
  return "Check inconclusive";
}

function updateResearch(researchValue) {
  inflight?.abort();
  inflight = undefined;
  byId("find-capture").disabled = false;
  byId("capture-result").replaceChildren();
  byId("capture-status").textContent = "";
  byId("url-links").replaceChildren();
  byId("answer").hidden = true;
  byId("saved-example").hidden = true;
  try {
    currentAddress = normalizeAddress(researchValue);
  } catch (error) {
    currentAddress = "";
    byId("url-status").textContent = researchValue.trim() ? error.message : "";
    renderImport();
    return;
  }
  const matchingCase = cases.find(record => addressKey(record.url) === addressKey(currentAddress));
  byId("url-status").textContent = "Other ways to explore " + currentAddress;
  byId("url-links").append(
    link("Browse all Wayback dates ↗", waybackCalendar(currentAddress)),
    link("Visit the original address ↗", currentAddress)
  );
  if (matchingCase) {
    const file = node("a","See our redirect history for this address ↓");
    file.href = "#case=" + matchingCase.id;
    byId("url-links").append(file);
  }
  renderImport();
}

async function findCapture(event) {
  event.preventDefault();
  updateResearch(urlInput.value);
  if (!currentAddress) return;
  const address = currentAddress;
  const day = byId("archive-date").value;
  const controller = new AbortController();
  inflight?.abort();
  inflight = controller;
  const timer = setTimeout(() => controller.abort(), 12000);
  const answer = byId("answer");
  answer.hidden = false;
  answer.dataset.state = "waiting";
  byId("find-capture").disabled = true;
  byId("capture-result").replaceChildren();
  byId("capture-status").textContent = "Asking the Wayback availability index…";
  try {
    const response = await fetch(availableURL(address,day),{
      signal:controller.signal, credentials:"omit", referrerPolicy:"no-referrer",
    });
    if (!response.ok) throw new Error("HTTP " + response.status);
    const data = await response.json();
    if (inflight !== controller) return;
    const result = closestCapture(data);
    if (result) {
      answer.dataset.state = "found";
      byId("capture-status").textContent = "Wayback lists a copy from " + captureLabel(result.stamp) + ". " + dateDifference(day,result.stamp);
      const open = link("Open the archived page ↗",result.replay);
      open.className = "action";
      byId("capture-result").append(open,link("Check the index entry ↗",availableURL(address,day)),
        node("p","Address in the archive · " + result.original),
        node("p","Check the page itself before citing it. The archive can point to a different address, and some pages or images may no longer load."));
    } else {
      answer.dataset.state = "unknown";
      byId("capture-status").textContent = "Wayback returned no match for this lookup. Try the calendar, another date or an older spelling of the address. The page may still exist.";
    }
  } catch {
    if (inflight === controller) {
      answer.dataset.state = "unknown";
      byId("capture-status").textContent = "The archive lookup failed. We could not tell whether a copy exists. Try again or open the Wayback calendar below.";
    }
  } finally {
    clearTimeout(timer);
    if (inflight === controller) {
      inflight = undefined;
      byId("find-capture").disabled = false;
    }
  }
}

function renderImport() {
  const matching = currentAddress ? imported.filter(row => addressKey(row.url) === addressKey(currentAddress)) : imported;
  byId("index-list").replaceChildren();
  byId("clear-index").hidden = !imported.length;
  byId("index-more").hidden = matching.length <= visibleIndex;
  if (!imported.length) {
    byId("index-status").textContent = "";
    return;
  }
  byId("index-status").textContent = currentAddress
    ? `${matching.length.toLocaleString()} entries for this address in ${imported.length.toLocaleString()} imported records.`
    : `${imported.length.toLocaleString()} imported entries. Investigate a URL to narrow this timeline.`;
  for (const row of matching.slice(0,visibleIndex)) {
    const item = node("li");
    item.append(node("span",`${captureLabel(row.date)} · ${row.format}${row.status ? " · HTTP " + row.status : ""}`, "event-meta"));
    if (row.replay) item.append(link(row.url + " ↗",row.replay));
    else item.append(node("span",row.url));
    if (row.mime) item.append(node("span",row.mime,"event-meta"));
    byId("index-list").append(item);
  }
}

async function openIndex(event) {
  const file = event.currentTarget.files[0];
  if (!file) return;
  try {
    if (file.size > 5 * 1024 * 1024) throw new Error("Choose an index export smaller than 5 MiB.");
    imported = parseIndex(await file.text());
    visibleIndex = 25;
    renderImport();
  } catch (error) {
    byId("index-status").textContent = error.message;
  }
  event.target.value = "";
}

function renderCases() {
  const query = byId("case-search").value.trim().toLowerCase();
  const displayed = cases.filter(item => [item.title,item.category,item.url,lastCheckLabel(item)].join(" ").toLowerCase().includes(query));
  caseList.replaceChildren();
  byId("case-status").textContent = displayed.length ? `${displayed.length} of ${cases.length} files` : "No files match. Try an address in the research field above.";
  for (const record of displayed) {
    const button = node("button",undefined,"case-button");
    button.type = "button";
    button.setAttribute("aria-pressed",String(selected === record.id));
    button.dataset.case = record.id;
    button.append(node("strong",record.title),node("small",new URL(record.url).hostname),node("small",lastCheckLabel(record)));
    const item = node("li");
    item.append(button);
    caseList.append(item);
  }
}

function archiveEvent(capture) {
  const row = node("li");
  row.append(
    node("span",`${captureLabel(capture.date)} · Wayback index`, "event-meta"),
    node("span",capture.original,"event-title"),
    node("span",capture.status ? `Recorded status ${capture.status}` : "Status unreported", "event-meta")
  );
  const links = node("div",undefined,"links");
  links.append(link("Open capture ↗",capture.archive),link("Index receipt ↗",capture.source));
  const compare=node("a","Compare screenshots");
  compare.href="#screenshots";
  links.append(compare);
  row.append(links);
  return row;
}

function checkEvent(check) {
  const row = node("li",undefined,"current");
  row.append(node("span",`${collectionDate} · HTTPS request during curation`,"event-meta"));
  if (check.hops.length) {
    row.append(node("strong",`${check.hops.length} redirect${check.hops.length === 1 ? "" : "s"} observed`));
    const list = node("ol",undefined,"hops");
    for (const hop of check.hops) list.append(node("li",`${hop.code} · ${hop.to}`));
    row.append(list);
  }
  if (check.status) {
    row.append(node("p",`Final response HTTP ${check.status}${check.title ? " · " + check.title : ""}`, "event-meta"));
    if (check.status >= 400) row.append(node("p","This check could not retrieve the page. The response may come from an intermediary.","event-meta"));
  } else {
    row.append(node("p","The request did not complete. Availability is inconclusive.","event-meta"));
  }
  const links = node("div",undefined,"links");
  links.append(link("Open checked URL ↗",check.requested));
  if (check.final && check.final !== check.requested) links.append(link("Open observed destination ↗",check.final));
  row.append(links);
  return row;
}

function renderRecord(record) {
  const panel = byId("record");
  panel.replaceChildren();
  const title = node("h2",record.title);
  title.id = "record-heading";
  title.tabIndex = -1;
  const heading = node("div");
  heading.append(node("p",record.category,"kicker"),title);
  const top = node("div",undefined,"record-top");
  const copy = node("button","Copy case link","button");
  copy.type = "button";
  const copied = node("p",undefined,"status");
  copied.setAttribute("role","status");
  copy.addEventListener("click",async () => {
    const url = new URL(location.href);
    url.hash = new URLSearchParams({case:record.id}).toString();
    try {
      await navigator.clipboard.writeText(url.href);
      copied.textContent = "Case link copied.";
    } catch {
      copied.replaceChildren(link("Open the shareable case link ↗",url.href));
    }
  });
  top.append(heading,copy);
  const research = node("button","Investigate this address","button");
  research.type = "button";
  research.addEventListener("click",() => {
    byId("archive-date").value = "";
    urlInput.value = record.url;
    updateResearch(record.url);
    urlInput.focus();
  });
  const actions = node("div",undefined,"links");
  actions.append(research,link("Full Wayback calendar ↗",waybackCalendar(record.url)));
  const timeline = node("ol",undefined,"timeline");
  for (const capture of [...record.captures].sort((a,b) => a.date.localeCompare(b.date))) timeline.append(archiveEvent(capture));
  timeline.append(checkEvent(record.checked));
  const replace = node("div",undefined,"replacement");
  replace.append(node("h3","Current publisher"),link(record.replacement + " ↗",record.replacement));
  panel.append(top,copied,node("p",record.url,"record-url"),node("p",record.notes,"record-intro"),actions,
    node("div",undefined,"record-separator"),node("h3","Evidence timeline"),timeline,replace);
}

function selectCase(id, updateHash = true) {
  const record = cases.find(item => item.id === id);
  if (!record) return;
  selected = id;
  if (updateHash) {
    const params = new URLSearchParams({case:id});
    history.replaceState(null,"","#" + params);
  }
  renderRecord(record);
  for (const button of caseList.querySelectorAll("button[data-case]")) {
    button.setAttribute("aria-pressed",String(button.dataset.case === id));
  }
}

function showExample(id) {
  const source = Array.from(byId("examples").content.children).find(item => item.id === id);
  if (!source) return;
  urlInput.value = source.dataset.address;
  byId("archive-date").value = source.dataset.day;
  updateResearch(urlInput.value);
  const panel = byId("saved-example");
  const example = source.cloneNode(true);
  example.querySelector('a[href*="#example="]').remove();
  example.querySelector(".paths").remove();
  const heading = example.querySelector("h2");
  heading.tabIndex = -1;
  panel.replaceChildren(example,node("p","These are saved Wayback index results. Each large date shows when the archive captured the page. Replay and images depend on the Internet Archive. Change the date above to look for another copy."));
  panel.hidden = false;
  heading.focus({preventScroll:true});
  byId("research").scrollIntoView();
}

function readLocation() {
  const params = new URLSearchParams(location.hash.slice(1));
  if (params.has("example")) showExample(params.get("example"));
  if (params.has("url")) {
    urlInput.value = params.get("url").slice(0,2048);
    byId("archive-date").value = params.get("date") || "";
    updateResearch(urlInput.value);
    byId("research").scrollIntoView();
  }
  if (cases.some(item => item.id === params.get("case"))) {
    selectCase(params.get("case"),false);
    byId("record-heading").focus();
    byId("record-heading").scrollIntoView();
  }
}

caseList.addEventListener("click",event => {
  const button = event.target.closest("button[data-case]");
  if (!button) return;
  selectCase(button.dataset.case);
  if (matchMedia("(max-width:740px)").matches) byId("record-heading").focus();
});
byId("case-search").addEventListener("input",renderCases);
byId("starters").addEventListener("click",event => {
  if (event.target.hash && event.target.hash === location.hash) readLocation();
});
urlInput.addEventListener("input",() => updateResearch(urlInput.value));
byId("archive-date").addEventListener("input",() => updateResearch(urlInput.value));
byId("url-form").addEventListener("submit",findCapture);
byId("index-file").addEventListener("change",openIndex);
byId("clear-index").addEventListener("click",() => {imported = []; visibleIndex = 25; renderImport();});
byId("index-more").addEventListener("click",() => { visibleIndex += 25; renderImport(); });
window.addEventListener("hashchange",() => readLocation());
readLocation();

try {
  const response = await fetch("./cases.json",{credentials:"same-origin"});
  if (!response.ok) throw new Error("Case index unavailable");
  const snapshot = await response.json();
  if (snapshot.version !== 1 || !Array.isArray(snapshot.cases) || !snapshot.cases.length) {
    throw new Error("Case index invalid");
  }
  cases = snapshot.cases;
  collectionDate = snapshot.date;
  byId("case-count").textContent = cases.length;
  byId("capture-count").textContent = cases.reduce((sum,item) => sum + item.captures.length,0);
  byId("checked").textContent = collectionDate;
  renderCases();
  selectCase(cases[0].id,false);
  if (new URLSearchParams(location.hash.slice(1)).has("case")) readLocation();
  if (currentAddress && byId("answer").hidden && byId("saved-example").hidden) updateResearch(urlInput.value);
} catch {
  byId("case-status").textContent = "The research files could not be loaded. You can still investigate an address above.";
}
