let currentGame=window.openai?.toolOutput?.game_id||window.openai?.toolOutput?.campaign?.game_id||null,gameEpoch=0,gameSwitching=false,gameLocked=false;
let sovereignTab="domain";
function isSovereignFoundation(a){return a.scope==="sovereign"&&["domain","general","army"].includes(a.sovereign_role)&&String(a.activation).toLowerCase()==="passive"&&!["parent_id","parent_ability_id","parent_skill_id"].some(k=>a[k])}
function visibleSovereignOperation(next,op){return op.known!==false&&(next.sovereignty.commanders.find(c=>c.id===op.commander_id)?.side!=="enemy"||op.known===true)}
const gameNames={"dnd-2024":"D&D 2024","age-of-convergence":"Age of Convergence","sovereign-system":"Sovereign System"};
const gameSelections={};
function sovereignCombatView(next){
  const allies=new Map((next.summons||[]).map(c=>[c.id,c]));
  if(next.game_id==="sovereign-system")for(const c of next.sovereignty?.commanders||[])if(c.side!=="enemy")allies.set(c.id,{...c,permanent:true});
  if(usesSovereignLaws(next))for(const c of next.sovereignty.formations)if(c.side!=="enemy")allies.set(c.id,c);
  return {...next,summons:[...allies.values()].filter(c=>activeActor(c)),enemies:(next.enemies||[]).filter(c=>activeActor(c,true))};
}
let lastGameContext="";
function selectedGameContext(){return {game_id:currentGame,campaign_id:state?.id||null,mode_selection_required:!currentGame,selection_only:true,rules_request:state?{campaign_id:state.id}:currentGame?{game_id:currentGame}:null}}
function publishGameContext(){
  const context=selectedGameContext(),key=JSON.stringify(context);if(key===lastGameContext)return;lastGameContext=key;
  if(standard)rpc("ui/update-model-context",{structuredContent:context}).catch(()=>{});
  try{window.openai?.setWidgetState?.({...window.openai.widgetState,game_id:currentGame,campaign_id:state?.id||null,modelContent:context,view_preferences:preferences})}catch{}
}
const sovereignNav=element("button");sovereignNav.id="nav-sovereignty";sovereignNav.className="section-link";sovereignNav.type="button";sovereignNav.dataset.target="sovereignty";sovereignNav.setAttribute("aria-controls","page-sovereignty");sovereignNav.hidden=true;
const sovereignCopy=element("span",undefined,"nav-copy");sovereignCopy.append(element("span","Sovereignty","nav-title"));const sovereignPreview=element("span","Domain, commanders and forces","panel-preview");sovereignPreview.id="sovereigntyPreview";sovereignCopy.append(sovereignPreview);sovereignNav.append(sovereignCopy);$("sectionNav").insertBefore(sovereignNav,$("nav-gallery"));sovereignNav.onclick=()=>selectCompanionPage("sovereignty");
const crown=document.createElementNS("http://www.w3.org/2000/svg","svg");crown.setAttribute("viewBox","0 0 24 24");crown.setAttribute("class","nav-icon");crown.setAttribute("fill","none");crown.setAttribute("stroke","currentColor");crown.setAttribute("stroke-width","1.5");crown.setAttribute("aria-hidden","true");const crownPath=document.createElementNS(crown.namespaceURI,"path");crownPath.setAttribute("d","M3 7l5 4 4-7 4 7 5-4-2 12H5L3 7ZM5 16h14");crown.append(crownPath);sovereignNav.prepend(crown);sovereignNav.append(element("span","08","nav-index"));
sovereignNav.onkeydown=event=>{if(!["ArrowRight","ArrowDown","ArrowLeft","ArrowUp","Home","End"].includes(event.key))return;event.preventDefault();const controls=[...document.querySelectorAll('#sectionNav [data-target]')].filter(b=>!b.hidden),index=controls.indexOf(sovereignNav),next=event.key==="Home"?0:event.key==="End"?controls.length-1:(index+(["ArrowRight","ArrowDown"].includes(event.key)?1:-1)+controls.length)%controls.length;controls[next].focus();controls[next].click()};

function activateGame(id){
  if(id!==null&&!gameNames[id])return;
  const changed=currentGame!==id;currentGame=id;
  document.documentElement.dataset.game=id||"";$("gameSelect").value=id||"";
  $("modePicker").hidden=Boolean(id);document.querySelector(".session-picker").hidden=!id;$("status").hidden=!id;$("overviewToolbar").hidden=!id;$("hud").hidden=!id||preferences.hud_hidden;$("hideHud").disabled=!id;$("newGame").disabled=!id||busy||deleting||deletionStarted;
  updateLayoutRail();
  renderSceneOptions(id);selectScene(preferences.game_scenes?.[id]||preferences.scene||scene,false);
  setDndNavigation(id==="dnd-2024");
  if(id==="sovereign-system"){
    const laws=usesSovereignLaws(state||{}),title="Core Powers";
    $("title-skills").textContent=title;$("nav-skills").querySelector(".nav-title").textContent=title;$("xpMeter").hidden=laws;
  }
  document.querySelector(".identity h1").textContent=id==="sovereign-system"?"Sovereign System":"DnDGPT";
  sovereignNav.hidden=id!=="sovereign-system";
  $("nav-gallery").querySelector(".nav-index").textContent=id==="sovereign-system"?"09":"08";
  if(changed){campaigns=[];$("session").replaceChildren(element("option","Select a saved game"));$("session").firstElementChild.value="";if(id!=="sovereign-system"&&document.querySelector('#sectionNav [aria-current="page"]')===sovereignNav)selectCompanionPage("character")}
}
function clearGameSnapshot(){
  selectingCampaign=false;
  resetDndLibraryPages();
  resetDashboardSearch();
  if(state)gameSelections[currentGame]=state.id;
  state=null;lastSelected=null;lastVerifiedAt=null;syncIssue=false;pending=null;dismissedProposal=null;
  renderSavedPlay(null);
  galleryReset(null);$("approval").hidden=true;$("resources").replaceChildren();$("hero").textContent="No campaign selected";$("progress").textContent="Select a saved game to continue.";$("location").textContent="";$("xpMeter").value=0;$("stateVersion").textContent="No saved state selected";$("lastEvent").textContent="";
  if(!deletionStarted){deletion=null;if($("deleteDialog").open)$("deleteDialog").close()}
  for(const id of ["character","skills","health","summons","equipment","quests","world","sovereignty"]){$(id).replaceChildren();paragraph($(id),"Select a saved game to view this chapter.","muted");if($(id+"Preview"))$(id+"Preview").textContent="No state selected"}
  renderChoices();updateSyncStatus();updateSaveTools();
}
async function switchGame(id){
  if(!gameNames[id]||id===currentGame||deleting||deletionStarted||busy)return;
  gameLocked=true;gameEpoch++;selectingCampaign=false;clearTimeout(savingTimer);clearGameSnapshot();activateGame(id);gameSwitching=true;
  publishGameContext();
  try{
    await callTool("get_dashboard_update",{game_id:id});
    const previous=gameSelections[id];
    if(previous&&campaigns.some(c=>c.id===previous))await callTool("get_dashboard_update",{campaign_id:previous,game_id:id});
    notice(campaigns.length?"Showing "+gameNames[id]+" saves.":"No "+gameNames[id]+" campaigns yet. Start one when ready.");
    publishGameContext();
    return true;
  }catch(error){notice(error.message);return false}finally{gameSwitching=false;updateSyncStatus()}
}
let sovereignSearchTargets=new Map();
const sovereignChildren=power=>["upgrades","evolutions"].flatMap(key=>Array.isArray(power[key])?power[key]:[]).filter(child=>child?.known_to_player!==false);
function sovereignEffect(parent,power,key){
  const detail=recordDetail(parent,power.name||"Recorded capability",key);
  detail.classList.add("sovereign-effect");
  if(power.rarity)detail.querySelector("summary").classList.add("rarity-"+String(power.rarity).toUpperCase());
  if(power.flavor_text)paragraph(detail,power.flavor_text,"ability-flavor");
  renderValue(detail,abilityCopy(power.mechanics_display??power.mechanics??power.description??power.effect??power.rules??power.full_rules));
  for(const child of sovereignChildren(power)){detail.append(element("h5",child.name||"Improvement"));renderValue(detail,upgradeContent(child,power))}
  return detail;
}
function renderPersonalPowers(root,powers){
  const info=state?.personal_progression;
  paragraph(root,info?.legacy_kit?"Your established powers. Earned development improves these powers.":"Your core powers. Each grows through its own upgrades.","chapter-note");
  if(info?.upgrades_available)paragraph(root,"Personal upgrades available · "+info.upgrades_available,"pending");
  if(!powers.length){paragraph(root,"Your personal powers will appear after class selection.","muted");return}
  const {index:list,article}=readingLayout(root);list.id="personalPowersList";list.setAttribute("role","group");list.setAttribute("aria-label","Personal powers");
  const selected=powers.find(p=>p.id===selectedAbilities.powers)||powers[0];
  for(const power of powers){
    const button=element("button",undefined,"index-entry"),rarity=String(power.rarity||"COMMON").toUpperCase();button.type="button";button.dataset.abilityId=power.id;
    button.append(element("span",power.name||"Unnamed power","entry-name rarity-"+rarity));
    const upgrades=["upgrades","evolutions","imprints","integrated_imprints"].reduce((n,key)=>n+(Array.isArray(power[key])?power[key].length:0),0);
    const meta=element("span",undefined,"entry-meta");meta.append(element("span",rarity,"entry-rarity rarity-"+rarity),element("span",upgrades+" improvement"+(upgrades===1?"":"s")));button.append(meta);
    button.setAttribute("aria-pressed",String(power===selected));button.onclick=()=>{selectedAbilities.powers=power.id;for(const row of list.children)row.setAttribute("aria-pressed",String(row===button));renderAbilityInspector(article,power)};list.append(button);
  }
  renderAbilityInspector(article,selected);
}
function sovereignRecords(card,next,entity,role){
  card.dataset.sovereignEntity=entity.id;
  const stats=[["HP",entity.hp===undefined?null:entity.hp+(entity.hp_max===undefined?"":" / "+entity.hp_max)],["DEF",entity.def??entity.defense],["Attack",entity.attack_bonus],["Damage",entity.damage]].filter(([label,value])=>meaningful(value,label));
  if(stats.length)paragraph(card,stats.map(([label,value])=>label+" "+value).join(" · "),"sovereign-meta");
  const field=role==="domain"?"capabilities":"abilities",caps=(entity[field]||[]).filter(cap=>cap.known_to_player!==false);
  const foundations=entity.side==="enemy"?[]:(next.abilities||[]).filter(power=>isSovereignFoundation(power)&&power.sovereign_role===role&&power.known_to_player!==false);
  const peers=role==="domain"?[entity]:next.sovereignty[role==="general"?"commanders":"formations"].filter(row=>row.side!=="enemy");
  const earned=[],used=new Set();
  for(const foundation of foundations){
    for(const child of sovereignChildren(foundation)){
      const refs=(child.sovereign_changes||[]).filter(ref=>ref.target_id===entity.id);
      const effects=caps.filter(cap=>cap.source_evolution_id===child.id||refs.some(ref=>ref.capability_id===cap.id));
      if(!refs.length&&!effects.length&&(child.sovereign_changes?.length||peers.length!==1))continue;
      for(const cap of effects)used.add(cap.id);
      earned.push({child,foundation,effects});
    }
  }
  for(const cap of caps)if(cap.source_evolution_id&&!used.has(cap.id)){
    const entry=earned.find(row=>row.child.id===cap.source_evolution_id);
    if(entry)entry.effects.push(cap);else earned.push({child:cap,foundation:{},effects:[cap]});used.add(cap.id);
  }
  const upgrades=element("section",undefined,"sovereign-earned");upgrades.dataset.sovereignUpgrades=entity.id;
  upgrades.append(element("h4","Earned upgrades · "+earned.length,"group"));
  if(!earned.length)paragraph(upgrades,"Your first permanent improvement will appear here.","muted");
  const seen=new Set();
  for(const {child,foundation,effects}of earned){
    if(seen.has(child.id))continue;seen.add(child.id);
    const entry=element("section",undefined,"sovereign-upgrade");entry.dataset.sovereignUpgrade=child.id;
    entry.append(element("h5",child.name||"Permanent upgrade",child.rarity?"rarity-"+String(child.rarity).toUpperCase():""));
    if(child.rarity)paragraph(entry,child.rarity,"sovereign-meta");
    const change=upgradeContent(child,foundation);
    if(change)renderValue(entry,change);
    else for(const effect of effects)renderValue(entry,abilityCopy(effect.mechanics_display??effect.mechanics??effect.description));
    if(change&&effects.length){const detail=recordDetail(entry,"Current effect",entity.id+"-"+child.id);for(const effect of effects)renderValue(detail,abilityCopy(effect.mechanics_display??effect.mechanics??effect.description))}
    upgrades.append(entry);
    if(!sovereignSearchTargets.has(foundation.id+":"+child.id))sovereignSearchTargets.set(foundation.id+":"+child.id,entry);
    if(!sovereignSearchTargets.has(foundation.id+":upgrades"))sovereignSearchTargets.set(foundation.id+":upgrades",upgrades);
  }
  card.append(upgrades);
  const core=caps.filter(cap=>!used.has(cap.id));
  const capabilities=element("section",undefined,"sovereign-core");capabilities.append(element("h4","Core capabilities","group"));
  for(const cap of core)sovereignEffect(capabilities,cap,entity.id+"-"+cap.id);
  for(const foundation of foundations){
    const base=foundation.base_mechanics_display??foundation.base_mechanics;
    if(base){const detail=recordDetail(capabilities,"Starting foundation",entity.id+"-base-"+foundation.id);renderValue(detail,abilityCopy(base))}
    else if(!core.length&&!earned.length)renderValue(capabilities,abilityCopy(foundation.mechanics_display??foundation.mechanics??foundation.full_rules));
    if(!base&&(core.length||earned.length)){const detail=recordDetail(capabilities,"Foundation reference",entity.id+"-foundation-"+foundation.id);paragraph(detail,"Recorded class description. Current values appear in this record’s header.","muted");renderValue(detail,abilityCopy(foundation.mechanics_display??foundation.mechanics??foundation.full_rules))}
    if(!sovereignSearchTargets.has(foundation.id+":rules"))sovereignSearchTargets.set(foundation.id+":rules",card);
    if(!sovereignSearchTargets.has(foundation.id+":upgrades"))sovereignSearchTargets.set(foundation.id+":upgrades",upgrades);
  }
  if(capabilities.children.length>1)card.append(capabilities);
}

function renderStartingSovereignKit(next){
  if(next.game_id!=="sovereign-system"||next.phase!=="character_draft")return;
  const root=element("section",undefined,"starting-sovereign-kit");root.append(element("h3","Your sovereignty","group"));
  paragraph(root,"Your domain, general and army grow through permanent Sovereign Evolutions.");
  const inspect=element("button","Inspect Sovereignty");inspect.type="button";inspect.onclick=()=>selectCompanionPage("sovereignty");root.append(inspect);
  const missing=next.rules_check?.sovereign_kit?.missing_roles||[];
  if(missing.length)paragraph(root,"Still taking shape: "+missing.map(fieldLabel).join(", ")+".","muted");
  $("character").append(root);
}
function sovereigntyCard(parent,title,meta,description){
  const card=element("section",undefined,"sovereign-card");card.append(element("h3",title));if(meta)paragraph(card,meta,"sovereign-meta");if(description)paragraph(card,description);parent.append(card);return card;
}
function renderSovereignBody(parent,next){
  const body=next.creation?.sovereign_body;if(!body)return;
  const modes={mobile:"Mobile sovereign",bound:"Bound core",distributed:"Distributed being"};
  const native=usesSovereignLaws(next);
  const card=sovereigntyCard(parent,body.form,modes[body.mode]||"Your body",native?undefined:body.description);card.dataset.sovereignScene="body";
  if(native)renderLawsAppearance(card,body,"body-appearance");
  if(body.mode==="bound"&&!native)paragraph(card,"Core location · "+body.core_location,"sovereign-meta");
  const detail=recordDetail(card,"How you act","sovereign-body-functions");
  renderFacts(detail,[["Reach",body.reach],["Movement",body.movement],["Manipulation",body.manipulation],["Communication",body.communication],
    ["Perception",body.perception],...(!usesSovereignLaws(next)?[["Vulnerability",body.vulnerability],["Primary attribute",body.primary_attribute]]:[])]);
}
function renderSovereignScenes(parent,next){
  const domain=next.sovereignty.domain,known=rows=>(rows||[]).filter(row=>row.known_to_player!==false);
  const objectives=(root,rows)=>{const list=element("ul",undefined,"sovereign-objectives");
    for(const row of rows||[]){const item=element("li",(row.status==="done"?"✓ ":row.status==="failed"?"× ":"○ ")+row.text);item.classList.toggle("done",row.status==="done");list.append(item)}root.append(list)};
  const holdings=known(domain.holdings);
  if(holdings.length){const card=sovereigntyCard(parent,"Your territory");card.dataset.sovereignScene="territory";
    for(const holding of holdings){const detail=recordDetail(card,holding.name+" · "+playerStatus(holding.status),"holding-"+holding.id);paragraph(detail,holding.description);
      if(holding.integration_basis)paragraph(detail,holding.integration_basis);objectives(detail,holding.integration_objectives)}}
  const assets=known(domain.assets);
  if(assets.length){const card=sovereigntyCard(parent,"Defenses & vital structures");card.dataset.sovereignScene="defenses";
    const list=element("ul",undefined,"sovereign-defenses");for(const asset of assets){const row=element("li"),core=asset.character_core===true;
      const hp=core?next.character.hp:asset.hp,max=core?next.character.hp_max:asset.hp_max,def=core?(next.character.defense??next.character.def):asset.defense;
      const detail=recordDetail(row,asset.name+" · HP "+hp+" / "+max,"asset-"+asset.id);paragraph(detail,asset.description);
      const zone=(domain.zones||[]).find(zone=>zone.id===asset.zone_id);paragraph(detail,[zone?.name,def===undefined?null:"DEF "+def].filter(Boolean).join(" · "),"sovereign-meta");list.append(row)}card.append(list)}
  const encounters=known(domain.encounters),active=encounters.filter(row=>row.status==="active"),closed=encounters.filter(row=>row.status!=="active");
  for(const encounter of active){const card=sovereigntyCard(parent,encounter.name,"Current encounter",encounter.situation);card.dataset.sovereignScene="encounter-"+encounter.id;
    const done=encounter.objectives.filter(row=>row.status==="done").length;paragraph(card,done+" / "+encounter.objectives.length+" objectives complete","sovereign-meta");objectives(card,encounter.objectives)}
  if(closed.length){const card=sovereigntyCard(parent,"Resolved encounters"),history=recordDetail(card,"Show past outcomes · "+closed.length,"sovereign-encounter-history");card.dataset.sovereignScene="encounter-history";
    for(const encounter of closed){const detail=recordDetail(history,encounter.name+" · "+playerStatus(encounter.status),"encounter-"+encounter.id);paragraph(detail,encounter.outcome||encounter.situation);objectives(detail,encounter.objectives)}}
}
function renderSovereignty(next){
  const root=$("sovereignty");root.replaceChildren();sovereignSearchTargets.clear();
  if((next.game_id||"age-of-convergence")!=="sovereign-system")return;
  const s=next.sovereignty;if(!s){paragraph(root,"Your domain has not been established yet.","muted");return}
  const ownCommanders=s.commanders.filter(c=>c.side!=="enemy").length,ownFormations=s.formations.filter(f=>f.side==="player").length;
  $("sovereigntyPreview").textContent="Domain "+s.domain.level+" · "+ownCommanders+(ownCommanders===1?" commander":" commanders")+" · "+ownFormations+(ownFormations===1?" formation":" formations");
  const tabs=element("div",undefined,"sovereign-tabs");tabs.setAttribute("role","tablist");tabs.setAttribute("aria-label","Sovereignty records");root.append(tabs);
  const panels={};
  for(const [id,label]of [["domain","Domain"],["commanders","Commanders"],["forces","Forces"],["operations","Operations & fronts"]]){
    const button=element("button",label);button.type="button";button.id="sovereign-tab-"+id;button.setAttribute("role","tab");button.setAttribute("aria-controls","sovereign-panel-"+id);
    const panel=element("div");panel.id="sovereign-panel-"+id;panel.setAttribute("role","tabpanel");panel.setAttribute("aria-labelledby",button.id);panels[id]=panel;
    const select=()=>{sovereignTab=id;for(const b of tabs.children){const on=b===button;b.setAttribute("aria-selected",String(on));b.tabIndex=on?0:-1}for(const [key,node]of Object.entries(panels))node.hidden=key!==id};button.onclick=select;tabs.append(button);root.append(panel);
    button.onkeydown=event=>{if(!["ArrowRight","ArrowLeft","Home","End"].includes(event.key))return;event.preventDefault();const controls=[...tabs.children],index=controls.indexOf(button);const target=event.key==="Home"?0:event.key==="End"?controls.length-1:(index+(event.key==="ArrowRight"?1:-1)+controls.length)%controls.length;controls[target].click();controls[target].focus()};
  }
  renderSovereignBody(panels.domain,next);
  renderSovereignScenes(panels.domain,next);
  const domain=sovereigntyCard(panels.domain,s.domain.name,"Domain level "+s.domain.level,s.domain.description);
  if(s.domain.limits)paragraph(domain,"Force capacity · "+s.formations.filter(f=>f.side==="player"&&f.status!=="destroyed").reduce((sum,f)=>sum+f.strength,0)+" / "+s.domain.limits.max_strength+" strength · "+s.domain.limits.max_formations+" formations","sovereign-meta");
  sovereignRecords(domain,next,s.domain,"domain");
  const credit=Math.max(0,s.ascension_earned-s.ascension_spent.length);if(credit)paragraph(domain,"Permanent developments to choose · "+credit,"pending");
  const milestone=s.domain.next_milestone;
  if(milestone){
    const section=sovereigntyCard(panels.domain,milestone.title,"Next domain level · "+milestone.target_level);
    const done=milestone.objectives.filter(o=>o.status==="done").length;const progress=element("progress");progress.max=milestone.objectives.length;progress.value=done;progress.setAttribute("aria-label","Domain milestone progress");section.append(progress);
    paragraph(section,done+" / "+milestone.objectives.length+" objectives complete","sovereign-meta");
    const list=element("ul",undefined,"sovereign-objectives");for(const o of milestone.objectives){const item=element("li",(o.status==="done"?"✓ ":"○ ")+o.text);if(o.status==="done")item.className="done";list.append(item)}section.append(list);
    const options=element("div",undefined,"development-options");
    for(const choice of milestone.choices){const button=element("button");button.type="button";button.disabled=done!==milestone.objectives.length;button.append(element("strong",choice.name),element("span",choice.description));button.onclick=()=>sendPrompt("Choose domain development "+choice.id+" ("+choice.name+") for milestone "+milestone.id+". Apply the published development and save it; no further approval.");options.append(button)}section.append(options);
  }
  if(s.developments.length){const history=recordDetail(panels.domain,"Completed developments","sovereign-developments");for(const d of s.developments)paragraph(history,"Level "+d.level+" · "+d.choice.name)}
  for(const c of s.commanders.filter(c=>c.side!=="enemy"||c.known===true)){const card=sovereigntyCard(panels.commanders,c.name,"Level "+c.level+" · XP "+(c.xp||0)+" / "+(100+50*(c.level-1))+" · "+playerStatus(c.status||"active"),c.description);if(c.nature)paragraph(card,c.nature);sovereignRecords(card,next,c,"general");if(c.equipment?.length){const gear=recordDetail(card,"Equipment","commander-gear-"+c.id);for(const item of c.equipment)renderValue(gear,item)}}
  if(!s.commanders.length)paragraph(panels.commanders,"Your first commander will appear here during creation.","muted");
  for(const f of s.formations.filter(f=>f.side==="player"||f.known===true)){const card=sovereigntyCard(panels.forces,f.name,(f.side==="player"?"Your forces":"Known opposing force")+" · "+f.strength+" / "+f.maximum_strength+" · "+playerStatus(f.status||"active"),f.description);paragraph(card,"Veterancy "+(f.veterancy||0)+" / 5 · XP "+(f.xp_total||0)+" · Cohesion "+f.morale,"sovereign-meta");const commander=s.commanders.find(c=>c.id===f.commander_id);if(commander)paragraph(card,"Commander · "+commander.name);const stats=recordDetail(card,"Formation rules","formation-"+f.id);renderFacts(stats,[["Attack",f.attack],["Defense",f.defense],["Power",f.power],["Armor",f.armor]]);sovereignRecords(card,next,f,"army")}
  for(const op of s.operations.filter(op=>visibleSovereignOperation(next,op))){const card=sovereigntyCard(panels.operations,op.name,playerStatus(op.status)+" · "+(op.status==="active"?(next.fictional_time_seconds>=op.due_at?"Report due":"Orders underway"):"Report recorded"),op.objective);paragraph(card,op.mandate);if(op.outcome)paragraph(card,op.outcome)}
  for(const front of s.fronts.filter(f=>f.known!==false)){const card=sovereigntyCard(panels.operations,front.name,playerStatus(front.status||"active"),front.objective);card.classList.add("sovereign-front");paragraph(card,"Your objective "+(front.player_progress||0)+" / "+front.target_progress);}
  if(s.battle_reports.length){const reports=recordDetail(panels.operations,"Battle reports","sovereign-battles");for(const r of s.battle_reports.slice(-10).reverse()){const front=s.fronts.find(f=>f.id===r.front_id);paragraph(reports,(front?.name||"Battle")+" · "+r.phases.length+" phases · "+playerStatus(r.outcome));}}
  if(!s.operations.length&&!s.fronts.length)paragraph(panels.operations,"Standing orders and battle fronts appear here when established.","muted");
  $("sovereign-tab-"+sovereignTab).click();
}
$("gameSelect").onchange=()=>switchGame($("gameSelect").value);
for(const button of document.querySelectorAll("[data-choose-game]"))button.onclick=async()=>{
  if(await switchGame(button.dataset.chooseGame))await sendPrompt("I choose "+gameNames[currentGame]+" (game_id="+currentGame+"). Continue my DnDGPT request using this game mode.");
};
$("newGame").onclick=()=>{if(currentGame)sendPrompt("Create a NEW "+gameNames[currentGame]+" campaign with game_id="+currentGame+". Read this game's rules and begin its normal creation choices. Preserve existing campaigns.")};
activateGame(currentGame);
