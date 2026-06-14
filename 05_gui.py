"""
================================================================
 HOLO-WEAVE  |  CINEMATIC GUI  |  FILE 5 of 5
 HOW TO RUN:
   1. pip install oracledb pymongo
   2. Make sure Oracle XE and MongoDB are running
   3. Update DB_PASSWORD below with your HR password
   4. python 05_gui.py
================================================================
"""
import tkinter as tk
from tkinter import font as tkfont, messagebox
import threading, random, datetime, re

# ── DB CONFIG — EDIT THESE ────────────────────────────────────
ORACLE_USER = "hr"
ORACLE_PASS = "hr123"          # ← change this to your password
ORACLE_DSN  = "localhost/xepdb1"    
MONGO_URI   = "mongodb://localhost:27017/"
MONGO_DB    = "holoweave_db"

# ── COLOURS ───────────────────────────────────────────────────
BG      = "#04050f"
BG2     = "#080d1a"
BG3     = "#0d1525"
WHITE   = "#e8f0ff"
GREY    = "#2a3a4a"
CYAN    = "#00f5ff"
GREEN   = "#00ff88"
RED     = "#ff3355"
GOLD    = "#ffc200"
# Movie themes
NE = {"pri":"#b44fff","sec":"#7c1fff","acc":"#ff44cc","glow":"#e0aaff","dim":"#3d1a6e","bg":"#06030f"}
SP = {"pri":"#ffc200","sec":"#c87800","acc":"#ff6600","glow":"#ffe066","dim":"#4a3000","bg":"#0f0800"}

MOVIES_LOCAL = {
    1: {"title":"NEON ESCAPE","genre":"Sci-Fi Thriller",
        "tagline":"The future is a lie. Break free.",
        "desc":"Year 2187. You wake inside a cryo-pod with no memory.\nThe facility is on lockdown. Every choice rewrites your fate.",
        **NE},
    2: {"title":"SHADOW PROTOCOL","genre":"Mystery / Crime",
        "tagline":"Some secrets were never meant to be found.",
        "desc":"A city drowned in corruption.\nYou are the only one who knows the truth.\nSurviving it is another matter entirely.",
        **SP},
}

SCENES_LOCAL = {
    1: {"name":"Awakening",     "text":"Your eyes snap open inside a cryo-pod. Alarms pulse crimson. Through frosted glass you see a corridor — and something moving. Your heartbeat is the only sound you trust.",
        "choices":[("Open the pod door",2),("Stay hidden in shaft",3)]},
    2: {"name":"Hallway",       "text":"The hallway stretches into darkness. A security robot pivots — its laser eye locks onto you. Time slows to a crawl.",
        "choices":[("Fight the robot",4),("Sneak past it",5)]},
    3: {"name":"Ventilation",   "text":"Cold metal groans beneath you. Ahead: absolute darkness. Behind: the unmistakable sound of robot boots on steel.",
        "choices":[("Continue crawling",5),("Go back",2)]},
    4: {"name":"Robot Battle",  "text":"Sparks erupt as you grapple with the machine. A magnetic override card glints inside its chest. One chance. Take it or leave it.",
        "choices":[("Use the override card",6),("Keep running",5)]},
    5: {"name":"Escape Hatch",  "text":"A rusted emergency hatch. Beyond it — open sky and something that feels like freedom. But the lab's deepest secret still pulses behind you.",
        "choices":[("Escape the facility",7),("Search the lab",6)]},
    6: {"name":"Secret Lab",    "text":"Holographic files hang in mid-air — experiments, cover-ups, names. You hold the proof the world has been waiting decades for.",
        "choices":[("Expose the truth",8),("Destroy the evidence",9)]},
    7: {"name":"Freedom",       "text":"ENDING A — FREEDOM\n\nYou emerge into blinding daylight. The facility detonates. You are free — and silent forever.","choices":[]},
    8: {"name":"Hero",          "text":"ENDING B — HERO\n\nThe files go viral in seconds. The corporation crumbles. Some call you hero. Others — threat.","choices":[]},
    9: {"name":"Shadow",        "text":"ENDING C — SHADOW\n\nThe servers melt. Truth burns to ash. You walk away clean — but the nightmare was never really over.","choices":[]},
    10:{"name":"The Call",      "text":"A burner phone rings at midnight. A dying informant says the mayor ordered three murders. They send a dead-drop address.",
        "choices":[("Go to the dead drop",11),("Set up a stake-out",12)]},
    11:{"name":"Dead Drop",     "text":"A damp alley behind an old bookshop. A sealed envelope: city officials, money transfers, a name you recognise. Your hands shake.",
        "choices":[("Confront the suspect",13),("Leak to the press",14)]},
    12:{"name":"Stake Out",     "text":"48 hours watching the penthouse. Then the lights go out. Someone else is watching you now.",
        "choices":[("Move in now",13),("Wait for backup",15)]},
    13:{"name":"Confrontation", "text":"You corner the suspect in a parking garage. They pull a gun. Your word against a city full of corrupt power.",
        "choices":[("Testify publicly",16),("Run and disappear",17)]},
    14:{"name":"Whistleblower", "text":"You leak everything to a journalist. Within hours your apartment is raided. The story is live — but so is the danger.",
        "choices":[("Go into hiding",17),("Keep pushing",16)]},
    15:{"name":"Final Evidence","text":"A hidden server room. All the proof you need. But destroying it would be safer — for you and everyone you love.",
        "choices":[("Preserve everything",16),("Destroy it all",17)]},
    16:{"name":"Justice",       "text":"ENDING A — JUSTICE\n\nThe mayor resigns live on air. Three arrests follow. It cost you everything — but it was worth it.","choices":[]},
    17:{"name":"Buried",        "text":"ENDING B — BURIED\n\nThe evidence is gone. The city goes quiet. Sometimes survival is the only victory.","choices":[]},
    18:{"name":"Hunted",        "text":"ENDING C — HUNTED\n\nYou trusted the wrong person. Now the city's most powerful man wants you dead. Run.","choices":[]},
}
MOVIE_START = {1: 1, 2: 10}

# ── DATABASE HELPERS ──────────────────────────────────────────
def oracle_connect():
    try:
        import oracledb
        return oracledb.connect(user=ORACLE_USER, password=ORACLE_PASS, dsn=ORACLE_DSN)
    except Exception as e:
        print(f"Oracle: {e}")
        return None

def mongo_connect():
    try:
        from pymongo import MongoClient
        c = MongoClient(MONGO_URI, serverSelectionTimeoutMS=2000)
        c.server_info()
        return c[MONGO_DB]
    except Exception as e:
        print(f"MongoDB: {e}")
        return None

def db_login(oc, username, password):
    if not oc: return None
    try:
        cur = oc.cursor()
        cur.execute("SELECT user_id,username,full_name FROM Users WHERE username=:u AND password_hash=:p",
                    {"u":username,"p":password})
        row = cur.fetchone()
        return {"user_id":row[0],"username":row[1],"full_name":row[2]} if row else None
    except: return None

def db_register(oc, username, email, password, full_name):
    if not oc: return False, "No Oracle connection"
    try:
        cur = oc.cursor()
        cur.execute("SELECT COUNT(*) FROM Users WHERE username=:u OR email=:e",{"u":username,"e":email})
        if cur.fetchone()[0] > 0:
            return False, "Username or email already exists"
        cur.execute("INSERT INTO Users(username,email,password_hash,full_name,tier_id) VALUES(:u,:e,:p,:f,1)",
                    {"u":username,"e":email,"p":password,"f":full_name})
        oc.commit()
        return True, "Account created!"
    except Exception as ex:
        return False, str(ex)

def db_save_progress(oc, mdb, user_id, movie_id, scene_id):
    # Oracle
    if oc:
        try:
            cur = oc.cursor()
            cur.execute(
                "MERGE INTO User_Progress up USING DUAL "
                "ON (up.user_id=:uid AND up.movie_id=:mid) "
                "WHEN MATCHED THEN UPDATE SET current_node_id=:sid,last_updated=SYSDATE,scenes_visited=scenes_visited+1 "
                "WHEN NOT MATCHED THEN INSERT(progress_id,user_id,movie_id,current_node_id,status,scenes_visited,started_at,last_updated) "
                "VALUES(SEQ_PROGRESS.NEXTVAL,:uid,:mid,:sid,'IN_PROGRESS',1,SYSDATE,SYSDATE)",
                {"uid":user_id,"mid":movie_id,"sid":scene_id})
            oc.commit()
        except: pass
    # MongoDB
    if mdb:
        try:
            mdb["user_progress"].update_one(
                {"user_id":user_id,"movie_id":movie_id},
                {"$set":{"current_scene_id":scene_id,"last_updated":datetime.datetime.now()},
                 "$push":{"scenes_visited":scene_id},"$setOnInsert":{"started_at":datetime.datetime.now()}},
                upsert=True)
        except: pass

def db_log_choice(oc, mdb, user_id, from_scene, to_scene, choice_text):
    if oc:
        try:
            cur = oc.cursor()
            cur.execute("SELECT choice_id FROM Choices WHERE from_node_id=:f AND to_node_id=:t",{"f":from_scene,"t":to_scene})
            row = cur.fetchone()
            if row:
                cid = row[0]
                cur.execute("INSERT INTO Choice_Log(user_id,choice_id,from_node_id,to_node_id) VALUES(:u,:c,:f,:t)",
                            {"u":user_id,"c":cid,"f":from_scene,"t":to_scene})
                cur.execute("UPDATE Choices SET times_chosen=times_chosen+1 WHERE choice_id=:c",{"c":cid})
                oc.commit()
        except: pass

def db_save_sentiment(oc, mdb, user_id, movie_id, scene_id, rating, emotion, comment):
    if oc:
        try:
            cur = oc.cursor()
            cur.execute("INSERT INTO Audience_Sentiment(user_id,movie_id,node_id,rating,emotion_tag,comment_text) VALUES(:u,:m,:n,:r,:e,:c)",
                        {"u":user_id,"m":movie_id,"n":scene_id,"r":rating,"e":emotion,"c":comment})
            oc.commit()
        except: pass
    if mdb:
        try:
            mdb["audience_sentiment"].insert_one({
                "user_id":user_id,"movie_id":movie_id,"scene_id":scene_id,
                "rating":rating,"emotion":emotion,"comment":comment,
                "submitted_at":datetime.datetime.now()})
        except: pass

def db_get_progress(oc, user_id):
    if not oc: return {}
    try:
        cur = oc.cursor()
        cur.execute("SELECT movie_id,current_node_id,status,completion_pct FROM User_Progress WHERE user_id=:u",{"u":user_id})
        return {r[0]:{"scene":r[1],"status":r[2],"pct":r[3]} for r in cur.fetchall()}
    except: return {}

# ── CANVAS HELPERS ────────────────────────────────────────────
def rrect(cv, x1,y1,x2,y2, r=12, **kw):
    pts=[x1+r,y1,x2-r,y1,x2,y1,x2,y1+r,x2,y2-r,x2,y2,x2-r,y2,x1+r,y2,x1,y2,x1,y2-r,x1,y1+r,x1,y1]
    return cv.create_polygon(pts, smooth=True, **kw)

def lerp(c1,c2,t):
    r1,g1,b1=int(c1[1:3],16),int(c1[3:5],16),int(c1[5:7],16)
    r2,g2,b2=int(c2[1:3],16),int(c2[3:5],16),int(c2[5:7],16)
    return "#{:02x}{:02x}{:02x}".format(int(r1+(r2-r1)*t),int(g1+(g2-g1)*t),int(b1+(b2-b1)*t))

# ── TYPEWRITER ────────────────────────────────────────────────
class Typewriter:
    def __init__(self, widget, text, delay=14, done_cb=None):
        self.w=widget; self.text=text; self.delay=delay
        self.done_cb=done_cb; self.idx=0; self._job=None
        self.w.config(state="normal"); self.w.delete("1.0","end"); self._tick()
    def _tick(self):
        if self.idx<=len(self.text):
            self.w.config(state="normal"); self.w.delete("1.0","end")
            self.w.insert("1.0",self.text[:self.idx]); self.w.config(state="disabled")
            self.idx+=1; self._job=self.w.after(self.delay,self._tick)
        else:
            if self.done_cb: self.done_cb()
    def skip(self):
        if self._job: self.w.after_cancel(self._job)
        self.w.config(state="normal"); self.w.delete("1.0","end")
        self.w.insert("1.0",self.text); self.w.config(state="disabled")
        if self.done_cb: self.done_cb()

# ── PARTICLES ─────────────────────────────────────────────────
class Particles:
    def __init__(self,cv,w,h,n=160,color=CYAN):
        self.cv=cv; self.w=w; self.h=h; self.pts=[]
        for _ in range(n):
            x=random.uniform(0,w); y=random.uniform(0,h)
            r=random.uniform(0.4,2.5); spd=random.uniform(0.08,0.5)
            c=random.choice([color,WHITE,lerp(color,WHITE,0.5)])
            oid=cv.create_oval(x-r,y-r,x+r,y+r,fill=c,outline="")
            self.pts.append([oid,x,y,r,spd])
    def tick(self):
        for p in self.pts:
            oid,x,y,r,spd=p; y-=spd; x+=random.uniform(-0.1,0.1)
            if y<-4: y=self.h+4; x=random.uniform(0,self.w)
            p[1]=x; p[2]=y; self.cv.coords(oid,x-r,y-r,x+r,y+r)

# ═══════════════════════════════════════════════════════════════
#  MAIN APPLICATION
# ═══════════════════════════════════════════════════════════════
class HoloWeave(tk.Tk):
    W,H = 1100,700

    def __init__(self):
        super().__init__()
        self.title("HOLO-WEAVE  ·  Interactive Cinema")
        self.geometry(f"{self.W}x{self.H}")
        self.resizable(False,False)
        self.configure(bg=BG)

        self._fonts()
        self.oc  = oracle_connect()
        self.mdb = mongo_connect()
        print(f"Oracle: {'LIVE' if self.oc else 'DEMO'} | MongoDB: {'LIVE' if self.mdb else 'DEMO'}")

        self.user     = None
        self.movie_id = None
        self.scene_id = None
        self.history  = []
        self._parts   = None
        self._tw      = None

        # layers
        self.bg_cv = tk.Canvas(self,width=self.W,height=self.H,bg=BG,highlightthickness=0)
        self.bg_cv.place(x=0,y=0)
        self._static_bg()

        self.ui = tk.Frame(self,bg=BG)
        self.ui.place(x=0,y=0,width=self.W,height=self.H)

        self._ptick()
        self.show_login()
        self.protocol("WM_DELETE_WINDOW",self._quit)

    def _fonts(self):
        self.f={
            "title": tkfont.Font(family="Courier",size=26,weight="bold"),
            "sub":   tkfont.Font(family="Courier",size=14,weight="bold"),
            "body":  tkfont.Font(family="Courier",size=11),
            "small": tkfont.Font(family="Courier",size=9),
            "micro": tkfont.Font(family="Courier",size=8),
            "btn":   tkfont.Font(family="Courier",size=11,weight="bold"),
            "bsm":   tkfont.Font(family="Courier",size=9,weight="bold"),
            "tag":   tkfont.Font(family="Courier",size=10),
        }

    def _static_bg(self):
        for x in range(0,self.W,60): self.bg_cv.create_line(x,0,x,self.H,fill="#0a1020",width=1)
        for y in range(0,self.H,60): self.bg_cv.create_line(0,y,self.W,y,fill="#0a1020",width=1)

    def _ptick(self):
        if self._parts: self._parts.tick()
        self.after(28,self._ptick)

    def _clear(self):
        for w in self.ui.winfo_children(): w.destroy()

    # ── reusable widgets ──────────────────────────────────────
    def _topbar(self, parent, l1, l2="", color=CYAN, h=80):
        b=tk.Canvas(parent,width=self.W,height=h,bg=BG2,highlightthickness=0)
        b.pack(fill="x")
        b.create_rectangle(0,0,self.W,3,fill=color,outline="")
        b.create_rectangle(0,4,self.W,6,fill=lerp(color,BG,0.6),outline="")
        b.create_text(self.W//2,30,text=l1,font=self.f["title"],fill=color)
        if l2: b.create_text(self.W//2,58,text=l2,font=self.f["small"],fill=lerp(color,WHITE,0.4))
        for x,a in [(18,"w"),(self.W-18,"e")]: b.create_text(x,h//2,text="◈",font=self.f["sub"],fill=color,anchor=a)
        return b

    def _btn(self, parent, text, cmd, color=CYAN, w=260, h=46, fk="btn"):
        c=tk.Canvas(parent,width=w,height=h,bg=BG,highlightthickness=0,cursor="hand2")
        def _d(hv=False):
            c.delete("all")
            rrect(c,2,2,w-2,h-2,r=10,fill=lerp(color,BG,0.85) if hv else BG2,outline=color,width=2)
            if hv: rrect(c,5,5,w-5,h-5,r=8,fill="",outline=lerp(color,WHITE,0.3),width=1)
            c.create_text(w//2,h//2,text=text,font=self.f[fk],fill=WHITE if hv else color,anchor="center")
        _d()
        c.bind("<Enter>",lambda e:_d(True)); c.bind("<Leave>",lambda e:_d(False))
        c.bind("<Button-1>",lambda e:cmd())
        return c

    def _entry(self, parent, ph, show=None, w=300):
        f=tk.Frame(parent,bg=BG3)
        e=tk.Entry(f,font=self.f["body"],bg=BG3,fg=GREY,insertbackground=CYAN,
                   relief="flat",bd=10,width=w//10,show=show or "")
        e.insert(0,ph)
        def fi(ev):
            if e.get()==ph: e.delete(0,"end"); e.config(fg=WHITE)
        def fo(ev):
            if not e.get(): e.insert(0,ph); e.config(fg=GREY)
        e.bind("<FocusIn>",fi); e.bind("<FocusOut>",fo); e.pack(padx=2,pady=2)
        tk.Frame(f,bg=CYAN,height=1).pack(fill="x")
        return f,e

    def _statusbar(self):
        b=tk.Canvas(self.ui,width=self.W,height=36,bg=BG2,highlightthickness=0)
        b.place(x=0,y=self.H-36)
        b.create_rectangle(0,0,self.W,1,fill=GREY,outline="")
        uname=(self.user["username"].upper() if self.user else "GUEST")
        mv=(MOVIES_LOCAL[self.movie_id]["title"] if self.movie_id else "---")
        oc_s="LIVE ●" if self.oc  else "DEMO ○"
        mg_s="LIVE ●" if self.mdb else "DEMO ○"
        b.create_text(14,18,text=f"USER: {uname}",font=self.f["micro"],fill=CYAN,anchor="w")
        b.create_text(self.W//2,18,text=f"MOVIE: {mv}  |  SCENE: {self.scene_id or '--'}",font=self.f["micro"],fill=GREY,anchor="center")
        b.create_text(self.W-14,18,text=f"ORACLE:{oc_s}  MONGO:{mg_s}",font=self.f["micro"],
                      fill=GREEN if self.oc else RED,anchor="e")

    def _flash(self, cb, color=CYAN, steps=10):
        ov=tk.Frame(self.ui,bg=color); ov.place(x=0,y=0,width=self.W,height=self.H)
        self.update_idletasks()
        def fade(s):
            if s<=0: ov.destroy(); cb(); return
            ov.configure(bg=lerp(BG,color,s/steps))
            self.after(22,lambda:fade(s-1))
        fade(steps)

    # ══════════════════════════════════════════════════════════
    #  SCREEN 1 — LOGIN
    # ══════════════════════════════════════════════════════════
    def show_login(self):
        self._clear()
        self._parts=Particles(self.bg_cv,self.W,self.H,200,CYAN)
        self.movie_id=None; self.scene_id=None; self.history=[]

        self._topbar(self.ui,"◈  HOLO-WEAVE  ◈","CLASSIFIED CINEMATIC INTERFACE  ·  IDENTITY VERIFICATION",CYAN)
        tk.Label(self.ui,text="WHERE YOUR CHOICES WRITE THE STORY",font=self.f["sub"],fg=GREY,bg=BG).pack(pady=(10,0))

        card=tk.Canvas(self.ui,width=480,height=430,bg=BG2,highlightthickness=0)
        card.place(x=(self.W-480)//2,y=115)
        rrect(card,3,3,477,427,r=18,fill=BG2,outline=CYAN,width=2)
        for cx,cy in [(20,20),(460,20),(20,410),(460,410)]: card.create_oval(cx-4,cy-4,cx+4,cy+4,fill=CYAN,outline="")
        card.create_text(240,40,text="[ IDENTITY VERIFICATION ]",font=self.f["sub"],fill=CYAN)

        # DB status
        oc_txt="● ORACLE LIVE" if self.oc  else "○ ORACLE DEMO"
        mg_txt="● MONGO LIVE"  if self.mdb else "○ MONGO DEMO"
        card.create_text(110,400,text=oc_txt,font=self.f["micro"],fill=GREEN if self.oc  else RED)
        card.create_text(370,400,text=mg_txt,font=self.f["micro"],fill=GREEN if self.mdb else RED)

        inner=tk.Frame(card,bg=BG2); inner.place(x=70,y=75)

        # tabs: Login / Register
        self._login_tab = tk.Frame(inner,bg=BG2)
        self._reg_tab   = tk.Frame(inner,bg=BG2)

        tab_row=tk.Frame(inner,bg=BG2); tab_row.pack(fill="x",pady=(0,16))
        self._tab_login_btn = self._btn(tab_row,"LOGIN",    lambda:self._switch_tab("login"),  CYAN, w=160,h=36,fk="bsm")
        self._tab_reg_btn   = self._btn(tab_row,"REGISTER", lambda:self._switch_tab("register"),GREY,w=160,h=36,fk="bsm")
        self._tab_login_btn.pack(side="left",padx=(0,8))
        self._tab_reg_btn.pack(side="left")

        # LOGIN FORM
        tk.Label(self._login_tab,text="USERNAME",font=self.f["small"],fg=NE["acc"],bg=BG2).pack(anchor="w")
        luf,self._lu=self._entry(self._login_tab,"Enter username",w=340); luf.pack(pady=(2,12))
        tk.Label(self._login_tab,text="PASSWORD",font=self.f["small"],fg=NE["acc"],bg=BG2).pack(anchor="w")
        lpf,self._lp=self._entry(self._login_tab,"Enter password",show="●",w=340); lpf.pack(pady=(2,16))
        self._lerr=tk.Label(self._login_tab,text="",font=self.f["small"],fg=RED,bg=BG2); self._lerr.pack()
        self._btn(self._login_tab,"▶  ENTER THE SYSTEM",self._do_login,CYAN,w=340,h=50).pack(pady=8)

        # REGISTER FORM
        tk.Label(self._reg_tab,text="FULL NAME",font=self.f["small"],fg=SP["acc"],bg=BG2).pack(anchor="w")
        rnf,self._rn=self._entry(self._reg_tab,"Enter full name",w=340); rnf.pack(pady=(2,8))
        tk.Label(self._reg_tab,text="USERNAME",font=self.f["small"],fg=SP["acc"],bg=BG2).pack(anchor="w")
        ruf,self._ru=self._entry(self._reg_tab,"Choose username",w=340); ruf.pack(pady=(2,8))
        tk.Label(self._reg_tab,text="EMAIL",font=self.f["small"],fg=SP["acc"],bg=BG2).pack(anchor="w")
        ref,self._re=self._entry(self._reg_tab,"Enter email",w=340); ref.pack(pady=(2,8))
        tk.Label(self._reg_tab,text="PASSWORD (min 6 chars)",font=self.f["small"],fg=SP["acc"],bg=BG2).pack(anchor="w")
        rpf,self._rp=self._entry(self._reg_tab,"Create password",show="●",w=340); rpf.pack(pady=(2,10))
        self._rerr=tk.Label(self._reg_tab,text="",font=self.f["small"],fg=RED,bg=BG2); self._rerr.pack()
        self._btn(self._reg_tab,"✦  CREATE ACCOUNT",self._do_register,GOLD,w=340,h=50).pack(pady=6)

        self._switch_tab("login")

    def _switch_tab(self, tab):
        self._login_tab.pack_forget(); self._reg_tab.pack_forget()
        if tab=="login":
            self._login_tab.pack(fill="x")
        else:
            self._reg_tab.pack(fill="x")

    def _do_login(self):
        u=self._lu.get().strip(); p=self._lp.get().strip()
        # VALIDATION
        if u in ("","Enter username"): self._lerr.config(text="⚠ Username required"); return
        if p in ("","Enter password"): self._lerr.config(text="⚠ Password required"); return
        if len(u)<3: self._lerr.config(text="⚠ Username too short (min 3)"); return
        usr=db_login(self.oc,u,p)
        if usr:
            self.user=usr
        else:
            # demo mode — accept any
            self.user={"user_id":1,"username":u,"full_name":u.title()}
        self._flash(self.show_movie_select,CYAN)

    def _do_register(self):
        n=self._rn.get().strip(); u=self._ru.get().strip()
        e=self._re.get().strip(); p=self._rp.get().strip()
        # VALIDATION
        if not n or n=="Enter full name":  self._rerr.config(text="⚠ Full name required"); return
        if not u or u=="Choose username":  self._rerr.config(text="⚠ Username required"); return
        if len(u)<3:                        self._rerr.config(text="⚠ Username min 3 chars"); return
        if not re.match(r"[^@]+@[^@]+\.[^@]+",e): self._rerr.config(text="⚠ Invalid email"); return
        if len(p)<6:                        self._rerr.config(text="⚠ Password min 6 chars"); return
        ok, msg = db_register(self.oc,u,e,p,n)
        if ok:
            self._rerr.config(text=f"✓ {msg} — Please login!", fg=GREEN)
            self.after(1500,lambda:self._switch_tab("login"))
        else:
            self._rerr.config(text=f"⚠ {msg}",fg=RED)

    # ══════════════════════════════════════════════════════════
    #  SCREEN 2 — MOVIE SELECT
    # ══════════════════════════════════════════════════════════
    def show_movie_select(self):
        self._clear()
        self._parts=Particles(self.bg_cv,self.W,self.H,160,NE["pri"])
        self._topbar(self.ui,"SELECT  YOUR  REALITY",
                     f"WELCOME,  {self.user['full_name'].upper()}  ·  CHOOSE YOUR TRANSMISSION",NE["pri"])
        tk.Label(self.ui,text="TWO WORLDS.  ONE TRUTH.  INFINITE ENDINGS.",
                 font=self.f["sub"],fg=lerp(NE["pri"],WHITE,0.4),bg=BG).pack(pady=(12,0))

        row=tk.Frame(self.ui,bg=BG); row.pack(pady=16,fill="x",padx=40)
        for mid,info in MOVIES_LOCAL.items(): self._movie_card(row,mid,info)

        bot=tk.Frame(self.ui,bg=BG); bot.pack(pady=6)
        self._btn(bot,"◈  MY PROFILE",self.show_profile,NE["acc"],w=200,h=38,fk="bsm").pack(side="left",padx=10)
        self._btn(bot,"⬡  LOGOUT",    self.show_login,  GREY,   w=140,h=38,fk="bsm").pack(side="left",padx=10)
        self._statusbar()

    def _movie_card(self, parent, mid, info):
        W2,H2=490,360
        c=tk.Canvas(parent,width=W2,height=H2,bg=info["bg"],highlightthickness=0,cursor="hand2")
        c.pack(side="left",padx=10)
        def _d(hv=False):
            c.delete("all")
            c.create_rectangle(0,0,W2,H2,fill=info["bg"],outline="")
            rrect(c,3,3,W2-3,H2-3,r=16,fill=lerp(info["bg"],info["pri"],0.08 if hv else 0),
                  outline=info["pri"] if hv else info["dim"],width=3 if hv else 1)
            c.create_rectangle(0,0,W2,4,fill=info["pri"],outline="")
            rrect(c,14,14,66,40,r=8,fill=info["dim"],outline=info["pri"],width=1)
            c.create_text(40,27,text=f"#{mid:02d}",font=self.f["tag"],fill=info["pri"],anchor="center")
            c.create_text(W2//2,76,text=info["title"],
                          font=tkfont.Font(family="Courier",size=24,weight="bold"),
                          fill=info["glow"] if hv else info["pri"],anchor="center")
            rrect(c,W2//2-65,100,W2//2+65,120,r=8,fill=info["dim"],outline=info["sec"],width=1)
            c.create_text(W2//2,110,text=info["genre"],font=self.f["small"],fill=info["acc"],anchor="center")
            c.create_line(40,134,W2-40,134,fill=info["dim"],width=1)
            c.create_text(W2//2,152,text=f'"{info["tagline"]}"',
                          font=tkfont.Font(family="Courier",size=9,slant="italic"),
                          fill=info["glow"],anchor="center")
            for i,ln in enumerate(info["desc"].split("\n")):
                c.create_text(W2//2,175+i*18,text=ln,font=self.f["micro"],fill=WHITE,anchor="center")
            c.create_text(W2//2,265,text="9 SCENES  ·  3 POSSIBLE ENDINGS",font=self.f["micro"],fill=info["sec"],anchor="center")
            rrect(c,W2//2-105,295,W2//2+105,325,r=12,fill=info["pri"] if hv else info["bg"],outline=info["pri"],width=2)
            c.create_text(W2//2,310,text="▶  PLAY  NOW",font=self.f["btn"],fill=BG if hv else info["pri"],anchor="center")
        _d()
        c.bind("<Enter>",lambda e:_d(True)); c.bind("<Leave>",lambda e:_d(False))
        c.bind("<Button-1>",lambda e:self._start_movie(mid))

    def _start_movie(self, mid):
        self.movie_id=mid; self.scene_id=MOVIE_START[mid]; self.history=[]
        self._flash(self.show_story,MOVIES_LOCAL[mid]["pri"])

    # ══════════════════════════════════════════════════════════
    #  SCREEN 3 — STORY
    # ══════════════════════════════════════════════════════════
    def show_story(self, sid=None):
        if sid is not None: self.scene_id=sid
        sc=SCENES_LOCAL[self.scene_id]; mv=MOVIES_LOCAL[self.movie_id]

        threading.Thread(target=db_save_progress,
            args=(self.oc,self.mdb,self.user["user_id"],self.movie_id,self.scene_id),
            daemon=True).start()

        self._clear()
        self._parts=Particles(self.bg_cv,self.W,self.H,140,mv["pri"])

        # top bar with progress
        bar=tk.Canvas(self.ui,width=self.W,height=90,bg=mv["bg"],highlightthickness=0); bar.pack(fill="x")
        bar.create_rectangle(0,0,self.W,4,fill=mv["pri"],outline="")
        bar.create_rectangle(0,5,self.W,7,fill=mv["sec"],outline="")
        bar.create_text(self.W//2,32,text=mv["title"],font=self.f["title"],fill=mv["pri"])
        bar.create_text(self.W//2,62,text=f"SCENE {self.scene_id}  ·  {sc['name'].upper()}",
                        font=self.f["small"],fill=mv["acc"])
        total=9; start=MOVIE_START[self.movie_id]; rel=self.scene_id-start+1
        prog=max(0,min(1,rel/total))
        bar.create_rectangle(60,78,self.W-60,84,fill=mv["dim"],outline="")
        bar.create_rectangle(60,78,60+int((self.W-120)*prog),84,fill=mv["pri"],outline="")

        pill=tk.Canvas(self.ui,width=self.W,height=26,bg=BG,highlightthickness=0); pill.pack()
        pill.create_text(self.W//2,13,text=f"◈  SCENE {rel} OF {total}  ◈",font=self.f["micro"],fill=GREY)

        # scene text
        cf=tk.Frame(self.ui,bg=mv["bg"]); cf.pack(padx=80,pady=(4,0),fill="x")
        tk.Frame(cf,bg=mv["pri"],height=2).pack(fill="x")
        tk.Frame(cf,bg=mv["sec"],height=1).pack(fill="x",pady=(1,0))
        self._stxt=tk.Text(cf,font=self.f["body"],bg=mv["bg"],fg=WHITE,
                           bd=0,relief="flat",wrap="word",height=7,
                           padx=28,pady=18,cursor="arrow",spacing1=5,state="normal")
        self._stxt.pack(fill="x")
        tk.Frame(cf,bg=mv["sec"],height=1).pack(fill="x")
        tk.Frame(cf,bg=mv["pri"],height=2).pack(fill="x",pady=(1,0))

        tk.Label(self.ui,text="[ CLICK TEXT TO SKIP ANIMATION ]",
                 font=self.f["micro"],fg=GREY,bg=BG).pack(pady=(3,0))

        self._cf=tk.Frame(self.ui,bg=BG)
        choices=sc["choices"]

        def _show():
            self._cf.pack(pady=(10,0))
            if choices:
                tk.Label(self._cf,text="▸  MAKE YOUR CHOICE  ◂",font=self.f["sub"],fg=mv["acc"],bg=BG).pack(pady=(0,8))
                br=tk.Frame(self._cf,bg=BG); br.pack()
                cols=[mv["pri"],mv["acc"]]
                for i,(ct,ns) in enumerate(choices):
                    def _mk(s=ns,t=ct):
                        def cmd():
                            threading.Thread(target=db_log_choice,
                                args=(self.oc,self.mdb,self.user["user_id"],self.scene_id,s,t),
                                daemon=True).start()
                            self.history.append(self.scene_id)
                            self._flash(lambda sv=s:self.show_story(sv),mv["pri"])
                        return cmd
                    self._btn(br,f"[ {ct.upper()} ]",_mk(),cols[i%2],w=350,h=54).pack(side="left",padx=12)
            else:
                # ENDING
                tk.Label(self._cf,text="◈  YOUR STORY HAS ENDED  ◈",font=self.f["sub"],fg=mv["acc"],bg=BG).pack(pady=(0,12))
                # sentiment widget
                sf=tk.Frame(self._cf,bg=BG2); sf.pack(pady=(0,10),padx=100,fill="x")
                tk.Label(sf,text="RATE THIS ENDING:",font=self.f["small"],fg=mv["acc"],bg=BG2).pack(pady=(8,4))
                sr=tk.Frame(sf,bg=BG2); sr.pack()
                self._rating=tk.IntVar(value=5)
                for v in range(1,11):
                    tk.Radiobutton(sr,text=str(v),variable=self._rating,value=v,
                                   bg=BG2,fg=mv["pri"],selectcolor=BG2,
                                   font=self.f["micro"],indicatoron=0,
                                   relief="flat",padx=6).pack(side="left")
                self._emotion=tk.StringVar(value="EXCITED")
                emos=["EXCITED","SCARED","HAPPY","SAD","SURPRISED","TENSE","RELIEVED","SHOCKED"]
                em_row=tk.Frame(sf,bg=BG2); em_row.pack(pady=4)
                tk.Label(em_row,text="EMOTION:",font=self.f["micro"],fg=GREY,bg=BG2).pack(side="left",padx=(8,4))
                tk.OptionMenu(em_row,self._emotion,*emos).pack(side="left")
                self._cmt=tk.Entry(sf,font=self.f["small"],bg=BG3,fg=WHITE,insertbackground=CYAN,
                                   relief="flat",bd=8,width=50); self._cmt.insert(0,"Add a comment (optional)")
                self._cmt.pack(pady=4)
                self._btn(sf,"◈  SUBMIT REVIEW",self._submit_sentiment,mv["acc"],w=240,h=36,fk="bsm").pack(pady=6)

                er=tk.Frame(self._cf,bg=BG); er.pack()
                self._btn(er,"↺  PLAY AGAIN",lambda:self._start_movie(self.movie_id),GREEN,w=200,h=46).pack(side="left",padx=8)
                self._btn(er,"⬡  MOVIE SELECT",self.show_movie_select,mv["pri"],w=200,h=46).pack(side="left",padx=8)
                self._btn(er,"◈  MY PROFILE",  self.show_profile,     mv["acc"],w=180,h=46).pack(side="left",padx=8)

        self._tw=Typewriter(self._stxt,sc["text"],delay=14,done_cb=_show)
        self._stxt.bind("<Button-1>",lambda e:self._tw.skip())

        # bottom row
        br2=tk.Frame(self.ui,bg=BG); br2.place(x=20,y=self.H-76)
        if self.history:
            self._btn(br2,"← BACK",self._go_back,GREY,w=100,h=32,fk="bsm").pack(side="left",padx=4)
        self._btn(br2,"◈ PROFILE",self.show_profile,mv["acc"],w=120,h=32,fk="bsm").pack(side="left",padx=4)
        self._statusbar()

    def _go_back(self):
        if self.history:
            self._flash(lambda:self.show_story(self.history.pop()),MOVIES_LOCAL[self.movie_id]["sec"])

    def _submit_sentiment(self):
        rating=self._rating.get(); emotion=self._emotion.get()
        comment=self._cmt.get().strip()
        if comment=="Add a comment (optional)": comment=""
        threading.Thread(target=db_save_sentiment,
            args=(self.oc,self.mdb,self.user["user_id"],self.movie_id,
                  self.scene_id,rating,emotion,comment),daemon=True).start()
        messagebox.showinfo("Thank you!","Review submitted! ◈")

    # ══════════════════════════════════════════════════════════
    #  SCREEN 4 — PROFILE
    # ══════════════════════════════════════════════════════════
    def show_profile(self):
        self._clear()
        self._parts=Particles(self.bg_cv,self.W,self.H,120,NE["acc"])
        self._topbar(self.ui,"◈  USER PROFILE","IDENTITY  ·  PROGRESS  ·  STATISTICS",NE["acc"],h=80)

        content=tk.Frame(self.ui,bg=BG); content.pack(padx=40,pady=14,fill="both",expand=True)

        # LEFT identity card
        lc=tk.Canvas(content,width=300,height=430,bg=BG2,highlightthickness=0); lc.pack(side="left",padx=(0,20))
        rrect(lc,3,3,297,427,r=16,fill=BG2,outline=NE["acc"],width=2)
        lc.create_text(150,34,text="IDENTITY CARD",font=self.f["sub"],fill=NE["acc"])
        lc.create_line(28,52,272,52,fill=GREY,width=1)
        ax,ay=150,108
        lc.create_oval(ax-48,ay-48,ax+48,ay+48,fill=NE["dim"],outline=NE["pri"],width=3)
        lc.create_text(ax,ay,text=(self.user["username"][0].upper() if self.user else "?"),
                       font=tkfont.Font(family="Courier",size=32,weight="bold"),fill=NE["pri"])
        lc.create_text(150,172,text=self.user["username"].upper(),font=self.f["sub"],fill=WHITE)
        lc.create_text(150,192,text=self.user.get("full_name",""),font=self.f["micro"],fill=GREY)
        lc.create_text(150,208,text=f"ID: {self.user.get('user_id','--')}",font=self.f["micro"],fill=GREY)
        lc.create_line(28,224,272,224,fill=GREY,width=1)
        rows=[("STATUS","ACTIVE"),("ORACLE",("LIVE" if self.oc else "DEMO")),
              ("MONGODB",("LIVE" if self.mdb else "DEMO")),
              ("SESSION",datetime.datetime.now().strftime("%H:%M"))]
        for i,(k,v) in enumerate(rows):
            y=242+i*34
            lc.create_text(40,y,text=k,font=self.f["micro"],fill=GREY,anchor="w")
            lc.create_text(262,y,text=v,font=self.f["tag"],
                           fill=GREEN if v in("ACTIVE","LIVE") else NE["acc"],anchor="e")
        lc.create_line(28,380,272,380,fill=GREY,width=1)
        lc.create_text(150,396,text="HOLO-WEAVE  v2.0",font=self.f["micro"],fill=GREY)

        bc=tk.Canvas(lc,width=190,height=34,bg=BG2,highlightthickness=0,cursor="hand2"); bc.place(x=55,y=386)
        def _bd(h=False):
            bc.delete("all"); rrect(bc,2,2,188,32,r=8,fill=lerp(NE["acc"],BG,0.8) if h else BG2,outline=NE["acc"],width=2)
            bc.create_text(95,16,text="← BACK",font=self.f["bsm"],fill=WHITE if h else NE["acc"],anchor="center")
        _bd(); bc.bind("<Enter>",lambda e:_bd(True)); bc.bind("<Leave>",lambda e:_bd(False))
        bc.bind("<Button-1>",lambda e:self._prof_back())

        # RIGHT progress
        rc=tk.Frame(content,bg=BG,width=660); rc.pack(side="left",fill="both",expand=True)
        tk.Label(rc,text="STORY  PROGRESS",font=self.f["sub"],fg=NE["acc"],bg=BG).pack(anchor="w",pady=(0,10))

        prog_data=db_get_progress(self.oc,self.user["user_id"])

        for mid,info in MOVIES_LOCAL.items():
            pc=tk.Canvas(rc,width=640,height=130,bg=info["bg"],highlightthickness=0); pc.pack(pady=8,fill="x")
            rrect(pc,3,3,637,127,r=14,fill=info["bg"],outline=info["dim"],width=1)
            pc.create_rectangle(0,0,640,4,fill=info["pri"],outline="")
            pc.create_text(18,26,text=info["title"],font=self.f["sub"],fill=info["pri"],anchor="w")
            pc.create_text(622,26,text=info["genre"],font=self.f["micro"],fill=info["sec"],anchor="e")

            if mid in prog_data:
                pd=prog_data[mid]; pct=float(pd.get("pct") or 0)
                pc.create_text(18,54,text=f"Status: {pd['status']}  |  Scene: {pd['scene']}  |  {pct:.0f}% complete",
                               font=self.f["small"],fill=WHITE,anchor="w")
                pc.create_rectangle(18,72,622,84,fill=info["dim"],outline="")
                pc.create_rectangle(18,72,18+int(604*pct/100),84,fill=info["pri"],outline="")
                # continue btn
                cc=tk.Canvas(pc,width=150,height=32,bg=info["bg"],highlightthickness=0,cursor="hand2"); cc.place(x=466,y=90)
                def _cd(h=False,inf=info,sc=pd["scene"]):
                    cc.delete("all"); rrect(cc,2,2,148,30,r=8,fill=lerp(inf["pri"],BG,0.7) if h else inf["bg"],outline=inf["pri"],width=2)
                    cc.create_text(75,15,text="▶ CONTINUE",font=self.f["bsm"],fill=WHITE if h else inf["pri"],anchor="center")
                _cd(); cc.bind("<Enter>",lambda e,f=_cd:f(True)); cc.bind("<Leave>",lambda e,f=_cd:f(False))
                def _cont(mv=mid,sc=pd["scene"],inf=info):
                    self.movie_id=mv; self.scene_id=sc; self.history=[]; self._flash(self.show_story,inf["pri"])
                cc.bind("<Button-1>",lambda e,f=_cont:f())
            else:
                pc.create_text(18,65,text="NOT STARTED",font=self.f["small"],fill=GREY,anchor="w")
                pc.create_rectangle(18,72,622,84,fill=info["dim"],outline="")
                sc2=tk.Canvas(pc,width=130,height=32,bg=info["bg"],highlightthickness=0,cursor="hand2"); sc2.place(x=480,y=90)
                def _sd(h=False,inf=info):
                    sc2.delete("all"); rrect(sc2,2,2,128,30,r=8,fill=lerp(inf["pri"],BG,0.7) if h else inf["bg"],outline=inf["pri"],width=2)
                    sc2.create_text(65,15,text="▶ START",font=self.f["bsm"],fill=WHITE if h else inf["pri"],anchor="center")
                _sd(); sc2.bind("<Enter>",lambda e,f=_sd:f(True)); sc2.bind("<Leave>",lambda e,f=_sd:f(False))
                def _st(mv=mid): self._start_movie(mv)
                sc2.bind("<Button-1>",lambda e,f=_st:f())

        self._statusbar()

    def _prof_back(self):
        if self.movie_id: self._flash(self.show_story,MOVIES_LOCAL[self.movie_id]["pri"])
        else: self._flash(self.show_movie_select,NE["pri"])

    def _quit(self):
        try:
            if self.oc: self.oc.close()
        except: pass
        self.destroy()

if __name__=="__main__":
    HoloWeave().mainloop()
