import streamlit as st, pandas as pd, json
from pathlib import Path
st.set_page_config(page_title="Card Optimizer India",page_icon="💳",layout="centered")
BASE=Path(__file__).parent
cards=pd.read_csv(BASE/"data/cards.csv"); rules=pd.read_csv(BASE/"data/card_rules.csv"); merchants=pd.read_csv(BASE/"data/merchants.csv",dtype={"likely_mcc":str})
try:
 from streamlit_local_storage import LocalStorage
 ls=LocalStorage()
except Exception: ls=None
def get_wallet():
 try:
  v=ls.getItem("card_optimizer_wallet") if ls else None
  return json.loads(v) if v else st.session_state.get("wallet",[])
 except: return st.session_state.get("wallet",[])
def save_wallet(v):
 st.session_state["wallet"]=v
 try:
  if ls: ls.setItem("card_optimizer_wallet",json.dumps(v))
 except: pass
if "wallet" not in st.session_state: st.session_state["wallet"]=get_wallet()
def find(q):
 q="".join(c.lower() if c.isalnum() else " " for c in q)
 return merchants[merchants.merchant_name.str.lower().str.contains(q.strip(),regex=False)] if q.strip() else merchants.iloc[0:0]
def rule(cid,typ,key):
 x=rules[(rules.card_id==cid)&(rules.rule_type==typ)&(rules.rule_key==str(key))]
 return x.iloc[0] if not x.empty else None
def calc(cid,amt,mid,mcc,ch):
 c=cards[cards.card_id==cid].iloc[0]; candidates=[]
 for typ,key in [("merchant",mid),("channel",ch),("mcc",mcc),("mcc","0000")]:
  if key and (r:=rule(cid,typ,key)) is not None and (r.channel in ("all",ch)): candidates.append(r)
 if not candidates:return c,0,0,"No mapped rule","Low"
 r=max(candidates,key=lambda x:float(x.rate)); val=amt*float(r.rate)
 if float(r.cap)>0: val=min(val,float(r.cap))
 return c,val,float(r.rate),r.category,r.confidence
st.markdown("<style>.block-container{max-width:760px;padding:1rem}div.stButton>button{width:100%;min-height:2.8rem}</style>",unsafe_allow_html=True)
st.title("💳 Card Optimizer India"); st.caption("Your wallet vs the wider card market")
st.header("💼 My cards")
opts=dict(zip(cards.card_id,cards.card_name)); wallet=st.multiselect("Select cards you own",list(opts),default=[x for x in st.session_state.wallet if x in opts],format_func=lambda x:opts[x])
if st.button("💾 Save my cards"): save_wallet(wallet); st.success(f"{len(wallet)} card(s) saved locally on this browser.")
st.caption("No card number, CVV or bank login is stored.")
st.header("🛒 Transaction")
q=st.text_input("Merchant / brand",placeholder="Amazon, Swiggy, Zomato...")
m=find(q); mid=None;mcc=""
if not m.empty:
 name=st.selectbox("Matched merchant",m.merchant_name.tolist()); row=m[m.merchant_name==name].iloc[0]; mid=row.merchant_id;mcc=str(row.likely_mcc);st.info(f"Likely MCC {mcc} • confidence {row.confidence}")
mcc=st.text_input("MCC (optional; actual statement MCC is best)",value=mcc,max_chars=4)
ch=st.selectbox("Channel",["online","offline","partner_app"]); amt=st.number_input("Amount (₹)",min_value=1.0,value=5000.0,step=500.0)
if st.button("🔎 COMPARE CARDS",type="primary"):
 if not wallet: st.warning("Save at least one card first."); st.stop()
 if not mcc.isdigit(): st.error("Select a merchant or enter a 4-digit MCC."); st.stop()
 own=sorted([calc(x,amt,mid,mcc,ch) for x in wallet],key=lambda x:x[1],reverse=True)
 market=sorted([calc(x,amt,mid,mcc,ch) for x in cards.card_id],key=lambda x:x[1],reverse=True)
 b=own[0]; mb=market[0]
 st.divider();st.subheader("🟢 Best card in YOUR wallet");st.success(f"### {b[0].card_name}\n\nEstimated value: ₹{b[1]:,.2f}")
 st.caption(f"Matched as {b[3]} • confidence {b[4]}")
 st.dataframe(pd.DataFrame([{"Card":x[0].card_name,"Value":f"₹{x[1]:,.2f}","Rate":f"{x[2]*100:.2f}%","Match":x[3],"In wallet":"Yes"} for x in own]),hide_index=True,use_container_width=True)
 st.subheader("🔵 Best card in MARKET database");st.info(f"🏆 **{mb[0].card_name}** — ₹{mb[1]:,.2f}")
 gap=mb[1]-b[1]
 if mb[0].card_id not in wallet and gap>0.5: st.warning(f"Potential additional value: **₹{gap:,.2f}**")
 elif mb[0].card_id in wallet: st.success("You already own the market-best card in the current database.")
 else: st.success("No material market advantage found.")
 st.dataframe(pd.DataFrame([{"#":i+1,"Card":x[0].card_name,"Value":f"₹{x[1]:,.2f}","Rate":f"{x[2]*100:.2f}%","In wallet":"Yes" if x[0].card_id in wallet else "No","Match":x[3]} for i,x in enumerate(market[:10])]),hide_index=True,use_container_width=True)
with st.expander("Card database"): st.dataframe(cards[["bank","card_name","network","annual_fee","reward_type","source_url"]],hide_index=True,use_container_width=True)
with st.expander("Merchant/MCC database"): st.dataframe(merchants,hide_index=True,use_container_width=True)
st.caption("MVP estimates only; issuer terms and actual transaction MCC control final rewards.")
