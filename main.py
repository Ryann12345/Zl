import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import json
import os
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, asdict
from enum import Enum


class RecordType(Enum):
    LOST = "失物"
    FOUND = "拾物"


class RecordStatus(Enum):
    UNCLAIMED = "未认领"
    CONTACTED = "已联系"
    RETURNED = "已归还"


ITEM_TYPES = ["电子产品", "证件类", "钱包/银行卡", "钥匙", "书籍", "衣物", "其他"]


@dataclass
class Record:
    id: str
    record_type: str
    item_name: str
    item_type: str
    location: str
    date: str
    contact_person: str
    contact_phone: str
    status: str
    notes: str
    created_at: str


class DataStore:
    def __init__(self, data_file: str = "data.json"):
        self.data_file = data_file
        self.records: List[Record] = []
        self._load_data()

    def _load_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.records = [Record(**item) for item in data]
            except (json.JSONDecodeError, KeyError):
                self.records = []
        else:
            self.records = []

    def _save_data(self):
        with open(self.data_file, "w", encoding="utf-8") as f:
            json.dump([asdict(r) for r in self.records], f, ensure_ascii=False, indent=2)

    def generate_id(self) -> str:
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        return f"R{timestamp}"

    def add_record(self, record: Record) -> Record:
        record.id = self.generate_id()
        record.created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.records.insert(0, record)
        self._save_data()
        return record

    def update_record(self, record_id: str, **kwargs) -> bool:
        for record in self.records:
            if record.id == record_id:
                for key, value in kwargs.items():
                    setattr(record, key, value)
                self._save_data()
                return True
        return False

    def delete_record(self, record_id: str) -> bool:
        for i, record in enumerate(self.records):
            if record.id == record_id:
                del self.records[i]
                self._save_data()
                return True
        return False

    def get_record(self, record_id: str) -> Optional[Record]:
        for record in self.records:
            if record.id == record_id:
                return record
        return None

    def get_all_records(self) -> List[Record]:
        return self.records

    def search_records(self, keyword: str = "", record_type: str = "", 
                       item_type: str = "", status: str = "") -> List[Record]:
        results = self.records
        
        if keyword:
            keyword = keyword.lower()
            results = [
                r for r in results
                if keyword in r.item_name.lower()
                or keyword in r.location.lower()
                or keyword in r.contact_person.lower()
            ]
        
        if record_type:
            results = [r for r in results if r.record_type == record_type]
        
        if item_type:
            results = [r for r in results if r.item_type == item_type]
        
        if status:
            results = [r for r in results if r.status == status]
        
        return results

    def get_statistics(self) -> Dict[str, Any]:
        today = datetime.now().strftime("%Y-%m-%d")
        total = len(self.records)
        unclaimed = len([r for r in self.records if r.status == "未认领"])
        returned = len([r for r in self.records if r.status == "已归还"])
        today_new = len([r for r in self.records if r.created_at.startswith(today)])
        
        return {
            "total": total,
            "unclaimed": unclaimed,
            "returned": returned,
            "today_new": today_new
        }


COLORS = {
    "bg_main": "#2563eb",
    "bg_main_hover": "#1d4ed8",
    "bg_lost": "#ef4444",
    "bg_found": "#10b981",
    "bg_unclaimed": "#f59e0b",
    "bg_contacted": "#3b82f6",
    "bg_returned": "#10b981",
    "bg_card": "#ffffff",
    "bg_sidebar": "#f8fafc",
    "bg_content": "#f1f5f9",
    "text_primary": "#1e293b",
    "text_secondary": "#64748b",
    "text_muted": "#94a3b8",
    "border": "#e2e8f0",
    "danger": "#ef4444",
    "danger_hover": "#dc2626",
}


class CustomButton(tk.Canvas):
    def __init__(self, parent, text="", command=None, style="primary", width=None, **kwargs):
        super().__init__(parent, highlightthickness=0, **kwargs)
        self.command = command
        self.style = style
        self.text = text
        
        style_configs = {
            "primary": {
                "bg": COLORS["bg_main"],
                "hover": COLORS["bg_main_hover"],
                "fg": "white",
                "height": 36,
                "min_width": 80
            },
            "secondary": {
                "bg": COLORS["bg_card"],
                "hover": "#f1f5f9",
                "fg": COLORS["text_primary"],
                "height": 36,
                "min_width": 80
            },
            "danger": {
                "bg": COLORS["danger"],
                "hover": COLORS["danger_hover"],
                "fg": "white",
                "height": 36,
                "min_width": 80
            },
            "small_primary": {
                "bg": COLORS["bg_main"],
                "hover": COLORS["bg_main_hover"],
                "fg": "white",
                "height": 28,
                "min_width": 70
            },
            "small_secondary": {
                "bg": COLORS["bg_card"],
                "hover": "#f1f5f9",
                "fg": COLORS["text_primary"],
                "height": 28,
                "min_width": 70
            },
        }
        
        self.configs = style_configs.get(style, style_configs["primary"])
        self.current_bg = self.configs["bg"]
        self.height = self.configs["height"]
        
        if width is None:
            text_width = len(text) * 12 + 24
            width = max(text_width, self.configs["min_width"])
        
        self.fixed_width = width
        
        self.configure(
            bg=self.current_bg, 
            height=self.height,
            width=self.fixed_width
        )
        
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)
        self.bind("<Configure>", self._draw)
        
        self._draw()
    
    def _draw(self, event=None):
        self.delete("all")
        width = self.winfo_width()
        height = self.winfo_height()
        
        radius = 8
        self._rounded_rect(0, 0, width, height, radius, fill=self.current_bg)
        
        self.create_text(
            width / 2, height / 2,
            text=self.text,
            fill=self.configs["fg"],
            font=("Microsoft YaHei UI", 10, "bold"),
            anchor="center"
        )
    
    def _rounded_rect(self, x1, y1, x2, y2, radius, **kwargs):
        points = [
            x1 + radius, y1,
            x2 - radius, y1,
            x2, y1, x2, y1 + radius,
            x2, y2 - radius, x2, y2,
            x2 - radius, y2,
            x1 + radius, y2,
            x1, y2, x1, y2 - radius,
            x1, y1 + radius, x1, y1
        ]
        return self.create_polygon(points, smooth=True, **kwargs)
    
    def _on_enter(self, event):
        self.current_bg = self.configs["hover"]
        self._draw()
    
    def _on_leave(self, event):
        self.current_bg = self.configs["bg"]
        self._draw()
    
    def _on_click(self, event):
        if self.command:
            self.command()


class StatusBadge(tk.Canvas):
    def __init__(self, parent, status: str, **kwargs):
        super().__init__(parent, highlightthickness=0, **kwargs)
        
        status_colors = {
            "未认领": {"bg": "#fef3c7", "fg": "#92400e"},
            "已联系": {"bg": "#dbeafe", "fg": "#1e40af"},
            "已归还": {"bg": "#d1fae5", "fg": "#065f46"},
        }
        
        colors = status_colors.get(status, status_colors["未认领"])
        self.configure(bg=parent.cget("bg"), height=24)
        
        self.status = status
        self.colors = colors
        
        self.bind("<Configure>", self._draw)
    
    def _draw(self, event=None):
        self.delete("all")
        
        text_width = len(self.status) * 14 + 16
        width = text_width
        height = 24
        
        radius = 12
        points = [
            radius, 0,
            width - radius, 0,
            width, 0, width, radius,
            width, height - radius, width, height,
            width - radius, height,
            radius, height,
            0, height, 0, height - radius,
            0, radius, 0, 0
        ]
        self.create_polygon(points, smooth=True, fill=self.colors["bg"])
        
        self.create_text(
            width / 2, height / 2,
            text=self.status,
            fill=self.colors["fg"],
            font=("Microsoft YaHei UI", 9, "bold"),
            anchor="center"
        )


class TypeBadge(tk.Canvas):
    def __init__(self, parent, record_type: str, **kwargs):
        super().__init__(parent, highlightthickness=0, **kwargs)
        
        type_colors = {
            "失物": {"bg": "#fee2e2", "fg": "#991b1b"},
            "拾物": {"bg": "#dcfce7", "fg": "#166534"},
        }
        
        colors = type_colors.get(record_type, type_colors["失物"])
        self.configure(bg=parent.cget("bg"), height=24)
        
        self.record_type = record_type
        self.colors = colors
        
        self.bind("<Configure>", self._draw)
    
    def _draw(self, event=None):
        self.delete("all")
        
        text_width = len(self.record_type) * 14 + 16
        width = text_width
        height = 24
        
        radius = 12
        points = [
            radius, 0,
            width - radius, 0,
            width, 0, width, radius,
            width, height - radius, width, height,
            width - radius, height,
            radius, height,
            0, height, 0, height - radius,
            0, radius, 0, 0
        ]
        self.create_polygon(points, smooth=True, fill=self.colors["bg"])
        
        self.create_text(
            width / 2, height / 2,
            text=self.record_type,
            fill=self.colors["fg"],
            font=("Microsoft YaHei UI", 9, "bold"),
            anchor="center"
        )


class StatCard(tk.Frame):
    def __init__(self, parent, title: str, value: int, icon: str, color: str, **kwargs):
        super().__init__(parent, bg=COLORS["bg_card"], **kwargs)
        
        self.configure(highlightbackground=COLORS["border"], highlightthickness=1)
        
        self.inner_frame = tk.Frame(self, bg=COLORS["bg_card"])
        self.inner_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        icon_label = tk.Label(
            self.inner_frame,
            text=icon,
            font=("Segoe UI Emoji", 28),
            bg=COLORS["bg_card"],
            fg=color
        )
        icon_label.pack(anchor="w")
        
        value_label = tk.Label(
            self.inner_frame,
            text=str(value),
            font=("Microsoft YaHei UI", 28, "bold"),
            bg=COLORS["bg_card"],
            fg=COLORS["text_primary"]
        )
        value_label.pack(anchor="w", pady=(8, 4))
        
        title_label = tk.Label(
            self.inner_frame,
            text=title,
            font=("Microsoft YaHei UI", 11),
            bg=COLORS["bg_card"],
            fg=COLORS["text_secondary"]
        )
        title_label.pack(anchor="w")


class RecordCard(tk.Frame):
    def __init__(self, parent, record: Record, on_view=None, on_edit=None, on_delete=None, on_return=None, **kwargs):
        super().__init__(parent, bg=COLORS["bg_card"], **kwargs)
        
        self.record = record
        self.on_view = on_view
        self.on_edit = on_edit
        self.on_delete = on_delete
        self.on_return = on_return
        
        self.CARD_WIDTH = 550
        self.configure(
            width=self.CARD_WIDTH,
            highlightbackground=COLORS["border"], 
            highlightthickness=1
        )
        
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        
        header_frame = tk.Frame(self, bg=COLORS["bg_card"])
        header_frame.pack(fill="x", padx=16, pady=(14, 8))
        
        type_icon = "🔍" if record.record_type == "失物" else "📦"
        icon_label = tk.Label(
            header_frame,
            text=type_icon,
            font=("Segoe UI Emoji", 18),
            bg=COLORS["bg_card"]
        )
        icon_label.pack(side="left")
        
        title_frame = tk.Frame(header_frame, bg=COLORS["bg_card"])
        title_frame.pack(side="left", padx=(10, 0), fill="x", expand=True)
        
        title_label = tk.Label(
            title_frame,
            text=record.item_name,
            font=("Microsoft YaHei UI", 12, "bold"),
            bg=COLORS["bg_card"],
            fg=COLORS["text_primary"],
            anchor="w"
        )
        title_label.pack(fill="x")
        
        badges_frame = tk.Frame(title_frame, bg=COLORS["bg_card"])
        badges_frame.pack(anchor="w", pady=(4, 0))
        
        type_badge = TypeBadge(badges_frame, record.record_type)
        type_badge.pack(side="left", padx=(0, 6))
        
        status_badge = StatusBadge(badges_frame, record.status)
        status_badge.pack(side="left")
        
        info_frame = tk.Frame(self, bg=COLORS["bg_card"])
        info_frame.pack(fill="x", padx=16, pady=(0, 10))
        
        info_items = [
            ("📍", f"{record.item_type} · {record.location}"),
            ("📅", record.date),
            ("👤", f"{record.contact_person} · {record.contact_phone}"),
        ]
        
        for icon, text in info_items:
            item_frame = tk.Frame(info_frame, bg=COLORS["bg_card"])
            item_frame.pack(anchor="w", pady=1)
            
            icon_label = tk.Label(
                item_frame,
                text=icon,
                font=("Segoe UI Emoji", 10),
                bg=COLORS["bg_card"]
            )
            icon_label.pack(side="left")
            
            text_label = tk.Label(
                item_frame,
                text=text,
                font=("Microsoft YaHei UI", 9),
                bg=COLORS["bg_card"],
                fg=COLORS["text_secondary"]
            )
            text_label.pack(side="left", padx=(4, 0))
        
        separator = tk.Frame(self, bg=COLORS["border"], height=1)
        separator.pack(fill="x", padx=16)
        
        actions_frame = tk.Frame(self, bg=COLORS["bg_card"])
        actions_frame.pack(fill="x", padx=16, pady=(12, 14))
        
        btn_width = 70
        
        delete_btn = CustomButton(
            actions_frame,
            text="删除",
            command=lambda: self._execute_callback(self.on_delete),
            style="danger",
            width=btn_width
        )
        delete_btn.pack(side="right")
        
        edit_btn = CustomButton(
            actions_frame,
            text="编辑",
            command=lambda: self._execute_callback(self.on_edit),
            style="small_primary",
            width=btn_width
        )
        edit_btn.pack(side="right", padx=(0, 6))
        
        if record.status != "已归还":
            return_btn = CustomButton(
                actions_frame,
                text="标记归还",
                command=lambda: self._execute_callback(self.on_return),
                style="small_secondary",
                width=btn_width
            )
            return_btn.pack(side="right", padx=(0, 6))
        
        view_btn = CustomButton(
            actions_frame,
            text="查看详情",
            command=lambda: self._execute_callback(self.on_view),
            style="small_secondary",
            width=btn_width
        )
        view_btn.pack(side="right", padx=(0, 6))
    
    def _on_enter(self, event):
        self.configure(highlightbackground=COLORS["bg_main"])
    
    def _on_leave(self, event):
        self.configure(highlightbackground=COLORS["border"])
    
    def _execute_callback(self, callback):
        if callback:
            callback(self.record)


class FormDialog(tk.Toplevel):
    def __init__(self, parent, title="", record: Record = None, on_save=None):
        super().__init__(parent)
        self.title(title)
        self.geometry("500x580")
        self.resizable(False, False)
        self.configure(bg=COLORS["bg_card"])
        self.transient(parent)
        self.grab_set()
        
        self.record = record
        self.on_save = on_save
        self.result = None
        
        center_window(self)
        
        self._create_widgets()
        
        if record:
            self._load_record()
    
    def _create_widgets(self):
        top_frame = tk.Frame(self, bg=COLORS["bg_card"])
        top_frame.pack(fill="x", padx=24, pady=16)
        
        title_label = tk.Label(
            top_frame,
            text=self.title(),
            font=("Microsoft YaHei UI", 14, "bold"),
            bg=COLORS["bg_card"],
            fg=COLORS["text_primary"]
        )
        title_label.pack(anchor="w")
        
        separator_top = tk.Frame(self, bg=COLORS["border"], height=1)
        separator_top.pack(fill="x", padx=24)
        
        scroll_container = tk.Frame(self, bg=COLORS["bg_card"])
        scroll_container.pack(fill="both", expand=True)
        
        canvas = tk.Canvas(
            scroll_container,
            bg=COLORS["bg_card"],
            highlightthickness=0
        )
        scrollbar = ttk.Scrollbar(scroll_container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=COLORS["bg_card"])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True, padx=(24, 0), pady=12)
        scrollbar.pack(side="right", fill="y", pady=12)
        
        self._bind_scroll_events(canvas)
        
        form_frame = tk.Frame(scrollable_frame, bg=COLORS["bg_card"])
        form_frame.pack(fill="both", expand=True, padx=(0, 8))
        
        self.entries = {}
        
        fields = [
            ("record_type", "记录类型 *", "combobox", ["失物", "拾物"]),
            ("item_name", "物品名称 *", "entry", None),
            ("item_type", "物品类型 *", "combobox", ITEM_TYPES),
            ("location", "丢失/拾取地点 *", "entry", None),
            ("date", "日期 *", "entry", None),
            ("contact_person", "联系人 *", "entry", None),
            ("contact_phone", "联系电话 *", "entry", None),
            ("status", "状态", "combobox", ["未认领", "已联系", "已归还"]),
            ("notes", "备注", "text", None),
        ]
        
        for field_name, label_text, widget_type, options in fields:
            field_frame = tk.Frame(form_frame, bg=COLORS["bg_card"])
            field_frame.pack(fill="x", pady=(0, 10))
            
            label = tk.Label(
                field_frame,
                text=label_text,
                font=("Microsoft YaHei UI", 9, "bold"),
                bg=COLORS["bg_card"],
                fg=COLORS["text_primary"]
            )
            label.pack(anchor="w", pady=(0, 4))
            
            if widget_type == "entry":
                entry = tk.Entry(
                    field_frame,
                    font=("Microsoft YaHei UI", 10),
                    bg=COLORS["bg_content"],
                    fg=COLORS["text_primary"],
                    relief="flat",
                    highlightthickness=1,
                    highlightbackground=COLORS["border"],
                    highlightcolor=COLORS["bg_main"],
                    insertbackground=COLORS["text_primary"]
                )
                entry.pack(fill="x", ipady=6)
                self.entries[field_name] = entry
                
                if field_name == "date":
                    entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
            
            elif widget_type == "combobox":
                entry = ttk.Combobox(
                    field_frame,
                    values=options,
                    font=("Microsoft YaHei UI", 10),
                    state="readonly"
                )
                entry.pack(fill="x")
                self.entries[field_name] = entry
                
                if field_name == "status":
                    entry.set("未认领")
                elif options:
                    entry.set(options[0])
            
            elif widget_type == "text":
                entry = tk.Text(
                    field_frame,
                    font=("Microsoft YaHei UI", 10),
                    bg=COLORS["bg_content"],
                    fg=COLORS["text_primary"],
                    relief="flat",
                    highlightthickness=1,
                    highlightbackground=COLORS["border"],
                    highlightcolor=COLORS["bg_main"],
                    insertbackground=COLORS["text_primary"],
                    height=4,
                    wrap="word"
                )
                entry.pack(fill="x")
                self.entries[field_name] = entry
        
        separator_bottom = tk.Frame(self, bg=COLORS["border"], height=1)
        separator_bottom.pack(fill="x", padx=24)
        
        buttons_frame = tk.Frame(self, bg=COLORS["bg_card"])
        buttons_frame.pack(fill="x", padx=24, pady=16)
        
        btn_width = 90
        
        cancel_btn = CustomButton(
            buttons_frame,
            text="取消",
            command=self.destroy,
            style="secondary",
            width=btn_width
        )
        cancel_btn.pack(side="right")
        
        save_btn = CustomButton(
            buttons_frame,
            text="保存记录",
            command=self._on_save_click,
            style="primary",
            width=btn_width
        )
        save_btn.pack(side="right", padx=(0, 12))
    
    def _bind_scroll_events(self, canvas):
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
    
    def _load_record(self):
        if self.record:
            self.entries["record_type"].set(self.record.record_type)
            self.entries["item_name"].insert(0, self.record.item_name)
            self.entries["item_type"].set(self.record.item_type)
            self.entries["location"].insert(0, self.record.location)
            self.entries["date"].delete(0, "end")
            self.entries["date"].insert(0, self.record.date)
            self.entries["contact_person"].insert(0, self.record.contact_person)
            self.entries["contact_phone"].insert(0, self.record.contact_phone)
            self.entries["status"].set(self.record.status)
            if self.record.notes:
                self.entries["notes"].insert("1.0", self.record.notes)
    
    def _on_save_click(self):
        record_type = self.entries["record_type"].get()
        item_name = self.entries["item_name"].get().strip()
        item_type = self.entries["item_type"].get()
        location = self.entries["location"].get().strip()
        date = self.entries["date"].get().strip()
        contact_person = self.entries["contact_person"].get().strip()
        contact_phone = self.entries["contact_phone"].get().strip()
        status = self.entries["status"].get()
        notes = self.entries["notes"].get("1.0", "end-1c").strip()
        
        if not all([record_type, item_name, item_type, location, date, contact_person, contact_phone]):
            messagebox.showwarning("提示", "请填写所有必填项（带 * 号）")
            return
        
        record_data = {
            "record_type": record_type,
            "item_name": item_name,
            "item_type": item_type,
            "location": location,
            "date": date,
            "contact_person": contact_person,
            "contact_phone": contact_phone,
            "status": status,
            "notes": notes,
        }
        
        if self.on_save:
            self.on_save(record_data)
        
        self.result = record_data
        self.destroy()


class DetailDialog(tk.Toplevel):
    def __init__(self, parent, record: Record):
        super().__init__(parent)
        self.title("记录详情")
        self.geometry("480x600")
        self.resizable(False, False)
        self.configure(bg=COLORS["bg_content"])
        self.transient(parent)
        self.grab_set()
        
        center_window(self)
        
        self._create_widgets(record)
    
    def _create_widgets(self, record: Record):
        top_frame = tk.Frame(self, bg=COLORS["bg_main"])
        top_frame.pack(fill="x")
        
        header_frame = tk.Frame(top_frame, bg=COLORS["bg_main"])
        header_frame.pack(fill="x", padx=24, pady=20)
        
        type_icon = "🔍" if record.record_type == "失物" else "📦"
        icon_label = tk.Label(
            header_frame,
            text=type_icon,
            font=("Segoe UI Emoji", 32),
            bg=COLORS["bg_main"]
        )
        icon_label.pack(side="left")
        
        title_info = tk.Frame(header_frame, bg=COLORS["bg_main"])
        title_info.pack(side="left", padx=(16, 0), fill="x", expand=True)
        
        title_label = tk.Label(
            title_info,
            text=record.item_name,
            font=("Microsoft YaHei UI", 18, "bold"),
            bg=COLORS["bg_main"],
            fg="white"
        )
        title_label.pack(anchor="w")
        
        badges_frame = tk.Frame(title_info, bg=COLORS["bg_main"])
        badges_frame.pack(anchor="w", pady=(8, 0))
        
        type_badge = TypeBadge(badges_frame, record.record_type)
        type_badge.pack(side="left", padx=(0, 8))
        
        status_badge = StatusBadge(badges_frame, record.status)
        status_badge.pack(side="left")
        
        scroll_container = tk.Frame(self, bg=COLORS["bg_content"])
        scroll_container.pack(fill="both", expand=True)
        
        canvas = tk.Canvas(
            scroll_container,
            bg=COLORS["bg_content"],
            highlightthickness=0
        )
        scrollbar = ttk.Scrollbar(scroll_container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=COLORS["bg_content"])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True, padx=(20, 0), pady=16)
        scrollbar.pack(side="right", fill="y", pady=16)
        
        content_frame = tk.Frame(scrollable_frame, bg=COLORS["bg_content"])
        content_frame.pack(fill="both", expand=True, padx=(0, 12))
        
        details = [
            ("📦", "物品类型", record.item_type),
            ("📍", "丢失/拾取地点", record.location),
            ("📅", "日期", record.date),
            ("👤", "联系人", record.contact_person),
            ("📞", "联系电话", record.contact_phone),
            ("📋", "状态", record.status),
        ]
        
        for icon, label, value in details:
            item_card = tk.Frame(content_frame, bg=COLORS["bg_card"])
            item_card.pack(fill="x", pady=(0, 10))
            item_card.configure(
                highlightbackground=COLORS["border"],
                highlightthickness=1
            )
            
            item_inner = tk.Frame(item_card, bg=COLORS["bg_card"])
            item_inner.pack(fill="x", padx=16, pady=14)
            
            icon_label = tk.Label(
                item_inner,
                text=icon,
                font=("Segoe UI Emoji", 16),
                bg=COLORS["bg_card"]
            )
            icon_label.pack(side="left")
            
            text_frame = tk.Frame(item_inner, bg=COLORS["bg_card"])
            text_frame.pack(side="left", padx=(14, 0), fill="x", expand=True)
            
            label_widget = tk.Label(
                text_frame,
                text=label,
                font=("Microsoft YaHei UI", 9),
                bg=COLORS["bg_card"],
                fg=COLORS["text_muted"]
            )
            label_widget.pack(anchor="w")
            
            value_widget = tk.Label(
                text_frame,
                text=value,
                font=("Microsoft YaHei UI", 12, "bold"),
                bg=COLORS["bg_card"],
                fg=COLORS["text_primary"]
            )
            value_widget.pack(anchor="w", pady=(2, 0))
        
        if record.notes:
            notes_card = tk.Frame(content_frame, bg=COLORS["bg_card"])
            notes_card.pack(fill="x", pady=(0, 10))
            notes_card.configure(
                highlightbackground=COLORS["border"],
                highlightthickness=1
            )
            
            notes_inner = tk.Frame(notes_card, bg=COLORS["bg_card"])
            notes_inner.pack(fill="x", padx=16, pady=14)
            
            notes_header = tk.Frame(notes_inner, bg=COLORS["bg_card"])
            notes_header.pack(fill="x", pady=(0, 8))
            
            notes_icon = tk.Label(
                notes_header,
                text="📝",
                font=("Segoe UI Emoji", 16),
                bg=COLORS["bg_card"]
            )
            notes_icon.pack(side="left")
            
            notes_label = tk.Label(
                notes_header,
                text="备注",
                font=("Microsoft YaHei UI", 10),
                bg=COLORS["bg_card"],
                fg=COLORS["text_muted"]
            )
            notes_label.pack(side="left", padx=(6, 0))
            
            notes_text = tk.Label(
                notes_inner,
                text=record.notes,
                font=("Microsoft YaHei UI", 11),
                bg=COLORS["bg_card"],
                fg=COLORS["text_primary"],
                justify="left",
                wraplength=380,
                anchor="w"
            )
            notes_text.pack(fill="x", anchor="w")
        
        bottom_frame = tk.Frame(self, bg=COLORS["bg_card"])
        bottom_frame.pack(fill="x")
        bottom_frame.configure(
            highlightbackground=COLORS["border"],
            highlightthickness=1
        )
        
        close_btn = CustomButton(
            bottom_frame,
            text="关闭",
            command=self.destroy,
            style="primary",
            width=100
        )
        close_btn.pack(side="right", padx=20, pady=16)


class DeleteConfirmDialog(tk.Toplevel):
    def __init__(self, parent, record: Record, on_confirm=None):
        super().__init__(parent)
        self.title("确认删除")
        self.geometry("350x180")
        self.resizable(False, False)
        self.configure(bg=COLORS["bg_card"])
        self.transient(parent)
        self.grab_set()
        
        self.on_confirm = on_confirm
        
        center_window(self)
        
        self._create_widgets(record)
    
    def _create_widgets(self, record: Record):
        container = tk.Frame(self, bg=COLORS["bg_card"])
        container.pack(fill="both", expand=True, padx=24, pady=24)
        
        icon_label = tk.Label(
            container,
            text="⚠️",
            font=("Segoe UI Emoji", 32),
            bg=COLORS["bg_card"]
        )
        icon_label.pack()
        
        message = f"确定要删除「{record.item_name}」这条记录吗？\n此操作不可撤销。"
        message_label = tk.Label(
            container,
            text=message,
            font=("Microsoft YaHei UI", 11),
            bg=COLORS["bg_card"],
            fg=COLORS["text_primary"],
            justify="center"
        )
        message_label.pack(pady=(16, 24))
        
        buttons_frame = tk.Frame(container, bg=COLORS["bg_card"])
        buttons_frame.pack(fill="x")
        
        cancel_btn = CustomButton(
            buttons_frame,
            text="取消",
            command=self.destroy,
            style="secondary"
        )
        cancel_btn.pack(side="right", padx=(12, 0))
        
        delete_btn = CustomButton(
            buttons_frame,
            text="删除",
            command=self._on_delete,
            style="danger"
        )
        delete_btn.pack(side="right")
    
    def _on_delete(self):
        if self.on_confirm:
            self.on_confirm()
        self.destroy()


class EmptyState(tk.Frame):
    def __init__(self, parent, message: str, sub_message: str = "", **kwargs):
        super().__init__(parent, bg=COLORS["bg_content"], **kwargs)
        
        container = tk.Frame(self, bg=COLORS["bg_content"])
        container.pack(expand=True)
        
        icon_label = tk.Label(
            container,
            text="📭",
            font=("Segoe UI Emoji", 64),
            bg=COLORS["bg_content"]
        )
        icon_label.pack()
        
        message_label = tk.Label(
            container,
            text=message,
            font=("Microsoft YaHei UI", 14, "bold"),
            bg=COLORS["bg_content"],
            fg=COLORS["text_secondary"]
        )
        message_label.pack(pady=(16, 8))
        
        if sub_message:
            sub_label = tk.Label(
                container,
                text=sub_message,
                font=("Microsoft YaHei UI", 11),
                bg=COLORS["bg_content"],
                fg=COLORS["text_muted"]
            )
            sub_label.pack()


def center_window(window):
    window.update_idletasks()
    width = window.winfo_width()
    height = window.winfo_height()
    x = (window.winfo_screenwidth() // 2) - (width // 2)
    y = (window.winfo_screenheight() // 2) - (height // 2)
    window.geometry('{}x{}+{}+{}'.format(width, height, x, y))


class ToastDialog(tk.Toplevel):
    def __init__(self, parent, message: str, message_type: str = "success"):
        super().__init__(parent)
        
        self.overrideredirect(True)
        self.attributes("-topmost", True)
        
        self.configure(bg="#333333")
        
        container = tk.Frame(self, bg="#333333")
        container.pack(fill="both", expand=True, padx=20, pady=12)
        
        icon_text = "✓" if message_type == "success" else "ℹ"
        icon_label = tk.Label(
            container,
            text=icon_text,
            font=("Segoe UI Emoji", 14),
            bg="#333333",
            fg="#4ade80" if message_type == "success" else "#60a5fa"
        )
        icon_label.pack(side="left")
        
        message_label = tk.Label(
            container,
            text=message,
            font=("Microsoft YaHei UI", 11),
            bg="#333333",
            fg="white"
        )
        message_label.pack(side="left", padx=(8, 0))
        
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        
        parent.update_idletasks()
        parent_width = parent.winfo_width()
        parent_x = parent.winfo_x()
        parent_y = parent.winfo_y()
        
        x = parent_x + (parent_width - width) // 2
        y = parent_y + 80
        
        self.geometry('{}x{}+{}+{}'.format(width, height, x, y))
        
        self.after(1500, self.destroy)


class MainApplication:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("校园失物招领管理工具")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 700)
        self.root.configure(bg=COLORS["bg_content"])
        
        self.data_store = DataStore()
        
        self._create_layout()
        self._refresh_data()
        
        center_window(self.root)
    
    def _create_layout(self):
        self.main_container = tk.Frame(self.root, bg=COLORS["bg_content"])
        self.main_container.pack(fill="both", expand=True)
        
        self.sidebar = tk.Frame(self.main_container, bg=COLORS["bg_sidebar"], width=240)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        
        self._create_sidebar()
        
        self.content_area = tk.Frame(self.main_container, bg=COLORS["bg_content"])
        self.content_area.pack(side="right", fill="both", expand=True, padx=24, pady=24)
        
        self._create_header()
        self._create_stats_section()
        self._create_filters_section()
        self._create_records_section()
    
    def _create_sidebar(self):
        logo_frame = tk.Frame(self.sidebar, bg=COLORS["bg_sidebar"])
        logo_frame.pack(fill="x", padx=24, pady=32)
        
        logo_icon = tk.Label(
            logo_frame,
            text="🏫",
            font=("Segoe UI Emoji", 32),
            bg=COLORS["bg_sidebar"]
        )
        logo_icon.pack(anchor="w")
        
        logo_title = tk.Label(
            logo_frame,
            text="校园失物招领",
            font=("Microsoft YaHei UI", 14, "bold"),
            bg=COLORS["bg_sidebar"],
            fg=COLORS["text_primary"]
        )
        logo_title.pack(anchor="w", pady=(8, 2))
        
        logo_subtitle = tk.Label(
            logo_frame,
            text="管理系统",
            font=("Microsoft YaHei UI", 10),
            bg=COLORS["bg_sidebar"],
            fg=COLORS["text_muted"]
        )
        logo_subtitle.pack(anchor="w")
        
        separator = tk.Frame(self.sidebar, bg=COLORS["border"], height=1)
        separator.pack(fill="x", padx=24)
        
        nav_items = [
            ("📊", "数据概览", self._go_to_overview),
            ("🔍", "失物记录", lambda: self._filter_by_type("失物")),
            ("📦", "拾物记录", lambda: self._filter_by_type("拾物")),
        ]
        
        for icon, text, command in nav_items:
            nav_frame = tk.Frame(self.sidebar, bg=COLORS["bg_sidebar"], cursor="hand2")
            nav_frame.pack(fill="x", padx=16, pady=4)
            
            nav_inner = tk.Frame(nav_frame, bg=COLORS["bg_sidebar"])
            nav_inner.pack(fill="x", padx=12, pady=12)
            
            nav_icon = tk.Label(
                nav_inner,
                text=icon,
                font=("Segoe UI Emoji", 16),
                bg=COLORS["bg_sidebar"]
            )
            nav_icon.pack(side="left")
            
            nav_text = tk.Label(
                nav_inner,
                text=text,
                font=("Microsoft YaHei UI", 11),
                bg=COLORS["bg_sidebar"],
                fg=COLORS["text_secondary"]
            )
            nav_text.pack(side="left", padx=(12, 0))
            
            nav_frame.bind("<Enter>", lambda e, f=nav_frame, i=nav_inner: self._on_nav_enter(f, i))
            nav_frame.bind("<Leave>", lambda e, f=nav_frame, i=nav_inner: self._on_nav_leave(f, i))
            nav_frame.bind("<Button-1>", lambda e, c=command: c())
            nav_inner.bind("<Button-1>", lambda e, c=command: c())
            nav_icon.bind("<Button-1>", lambda e, c=command: c())
            nav_text.bind("<Button-1>", lambda e, c=command: c())
    
    def _on_nav_enter(self, frame, inner):
        frame.configure(bg=COLORS["bg_main"])
        inner.configure(bg=COLORS["bg_main"])
        for widget in inner.winfo_children():
            widget.configure(bg=COLORS["bg_main"], fg="white")
    
    def _on_nav_leave(self, frame, inner):
        frame.configure(bg=COLORS["bg_sidebar"])
        inner.configure(bg=COLORS["bg_sidebar"])
        for widget in inner.winfo_children():
            widget.configure(bg=COLORS["bg_sidebar"], fg=COLORS["text_secondary"])
    
    def _create_header(self):
        header_frame = tk.Frame(self.content_area, bg=COLORS["bg_content"])
        header_frame.pack(fill="x", pady=(0, 24))
        
        title_frame = tk.Frame(header_frame, bg=COLORS["bg_content"])
        title_frame.pack(side="left")
        
        welcome_label = tk.Label(
            title_frame,
            text="欢迎使用",
            font=("Microsoft YaHei UI", 12),
            bg=COLORS["bg_content"],
            fg=COLORS["text_muted"]
        )
        welcome_label.pack(anchor="w")
        
        main_title = tk.Label(
            title_frame,
            text="失物招领管理",
            font=("Microsoft YaHei UI", 20, "bold"),
            bg=COLORS["bg_content"],
            fg=COLORS["text_primary"]
        )
        main_title.pack(anchor="w", pady=(4, 0))
        
        add_btn = CustomButton(
            header_frame,
            text="+ 新增记录",
            command=self._add_record,
            style="primary"
        )
        add_btn.pack(side="right")
    
    def _create_stats_section(self):
        self.stats_frame = tk.Frame(self.content_area, bg=COLORS["bg_content"])
        self.stats_frame.pack(fill="x", pady=(0, 24))
    
    def _refresh_stats(self):
        for widget in self.stats_frame.winfo_children():
            widget.destroy()
        
        stats = self.data_store.get_statistics()
        
        stat_configs = [
            ("总记录数", stats["total"], "📊", COLORS["bg_main"]),
            ("未处理", stats["unclaimed"], "⏳", COLORS["bg_unclaimed"]),
            ("已归还", stats["returned"], "✅", COLORS["bg_returned"]),
            ("今日新增", stats["today_new"], "📅", COLORS["bg_found"]),
        ]
        
        for title, value, icon, color in stat_configs:
            stat_card = StatCard(self.stats_frame, title, value, icon, color)
            stat_card.pack(side="left", fill="x", expand=True, padx=(0, 16))
        
        if len(stat_configs) > 0:
            stat_card.pack_configure(padx=0)
    
    def _create_filters_section(self):
        filters_frame = tk.Frame(self.content_area, bg=COLORS["bg_card"])
        filters_frame.pack(fill="x", pady=(0, 24))
        filters_frame.configure(highlightbackground=COLORS["border"], highlightthickness=1)
        
        inner_frame = tk.Frame(filters_frame, bg=COLORS["bg_card"])
        inner_frame.pack(fill="x", padx=16, pady=12)
        
        search_container = tk.Frame(inner_frame, bg=COLORS["bg_card"])
        search_container.pack(fill="x")
        
        search_label = tk.Label(
            search_container,
            text="🔍",
            font=("Segoe UI Emoji", 14),
            bg=COLORS["bg_card"]
        )
        search_label.pack(side="left")
        
        self.search_entry = tk.Entry(
            search_container,
            font=("Microsoft YaHei UI", 10),
            bg=COLORS["bg_content"],
            fg=COLORS["text_primary"],
            relief="flat",
            highlightthickness=1,
            highlightbackground=COLORS["border"],
            highlightcolor=COLORS["bg_main"],
            insertbackground=COLORS["text_primary"],
            width=35
        )
        self.search_entry.pack(side="left", padx=(8, 16), ipady=6)
        self.search_entry.insert(0, "搜索物品名称、地点、联系人...")
        self.search_entry.bind("<FocusIn>", self._on_search_focus_in)
        self.search_entry.bind("<FocusOut>", self._on_search_focus_out)
        self.search_entry.bind("<KeyRelease>", self._on_search_change)
        
        filter_items = [
            ("记录类型", ["全部", "失物", "拾物"], "type_filter"),
            ("物品类型", ["全部"] + ITEM_TYPES, "item_filter"),
            ("状态", ["全部", "未认领", "已联系", "已归还"], "status_filter"),
        ]
        
        self.filter_vars = {}
        
        for label_text, options, var_name in filter_items:
            item_frame = tk.Frame(search_container, bg=COLORS["bg_card"])
            item_frame.pack(side="left", padx=(0, 12))
            
            label = tk.Label(
                item_frame,
                text=label_text,
                font=("Microsoft YaHei UI", 9),
                bg=COLORS["bg_card"],
                fg=COLORS["text_muted"]
            )
            label.pack(side="left", padx=(0, 6))
            
            self.filter_vars[var_name] = tk.StringVar(value=options[0])
            combobox = ttk.Combobox(
                item_frame,
                textvariable=self.filter_vars[var_name],
                values=options,
                font=("Microsoft YaHei UI", 9),
                state="readonly",
                width=10
            )
            combobox.pack(side="left")
            combobox.bind("<<ComboboxSelected>>", self._on_filter_change)
        
        self.refresh_btn = CustomButton(
            search_container,
            text="🔄 刷新",
            command=self._refresh_data,
            style="small_secondary"
        )
        self.refresh_btn.pack(side="right")
    
    def _on_search_focus_in(self, event):
        if self.search_entry.get() == "搜索物品名称、地点、联系人...":
            self.search_entry.delete(0, "end")
            self.search_entry.configure(fg=COLORS["text_primary"])
    
    def _on_search_focus_out(self, event):
        if not self.search_entry.get().strip():
            self.search_entry.delete(0, "end")
            self.search_entry.insert(0, "搜索物品名称、地点、联系人...")
            self.search_entry.configure(fg=COLORS["text_muted"])
    
    def _on_search_change(self, event):
        self._refresh_records()
    
    def _on_filter_change(self, event):
        self._refresh_records()
    
    def _create_records_section(self):
        self.records_container = tk.Frame(self.content_area, bg=COLORS["bg_content"])
        self.records_container.pack(fill="both", expand=True)
        
        self.records_header = tk.Frame(self.records_container, bg=COLORS["bg_content"])
        self.records_header.pack(fill="x", pady=(0, 12))
        
        self.records_count_label = tk.Label(
            self.records_header,
            text="",
            font=("Microsoft YaHei UI", 12, "bold"),
            bg=COLORS["bg_content"],
            fg=COLORS["text_primary"]
        )
        self.records_count_label.pack(side="left")
        
        self.records_scroll_frame = tk.Frame(self.records_container, bg=COLORS["bg_content"])
        self.records_scroll_frame.pack(fill="both", expand=True)
        
        scroll_wrapper = tk.Frame(self.records_scroll_frame, bg=COLORS["bg_card"])
        scroll_wrapper.pack(fill="both", expand=True)
        scroll_wrapper.configure(
            highlightbackground=COLORS["border"], 
            highlightthickness=1
        )
        
        inner_scroll = tk.Frame(scroll_wrapper, bg=COLORS["bg_content"])
        inner_scroll.pack(fill="both", expand=True, padx=2, pady=2)
        
        self.canvas = tk.Canvas(
            inner_scroll,
            bg=COLORS["bg_content"],
            highlightthickness=0
        )
        self.scrollbar = ttk.Scrollbar(
            inner_scroll,
            orient="vertical",
            command=self.canvas.yview
        )
        self.scrollable_frame = tk.Frame(self.canvas, bg=COLORS["bg_content"])
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas_window = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        
        self.canvas.bind(
            "<Configure>",
            lambda e: self._on_canvas_configure(e)
        )
        
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y", padx=(2, 0))
        
        self._bind_mouse_wheel()
    
    def _on_canvas_configure(self, event):
        self.canvas.itemconfig(self.canvas_window, width=event.width)
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
    
    def _bind_mouse_wheel(self):
        def _on_mousewheel(event):
            self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        self.canvas.bind_all("<MouseWheel>", _on_mousewheel)
    
    def _force_update_scrollregion(self):
        self.root.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
    
    def _refresh_records(self):
        keyword = self.search_entry.get().strip()
        if keyword == "搜索物品名称、地点、联系人...":
            keyword = ""
        
        record_type = self.filter_vars["type_filter"].get()
        record_type = "" if record_type == "全部" else record_type
        
        item_type = self.filter_vars["item_filter"].get()
        item_type = "" if item_type == "全部" else item_type
        
        status = self.filter_vars["status_filter"].get()
        status = "" if status == "全部" else status
        
        records = self.data_store.search_records(
            keyword=keyword,
            record_type=record_type,
            item_type=item_type,
            status=status
        )
        
        count_text = f"共 {len(records)} 条记录"
        self.records_count_label.configure(text=count_text)
        
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        if not records:
            has_data = len(self.data_store.get_all_records()) > 0
            has_filter = keyword or record_type or item_type or status
            
            if has_data and has_filter:
                empty_state = EmptyState(
                    self.scrollable_frame,
                    "没有找到匹配的记录",
                    "尝试调整搜索条件或筛选器"
                )
                empty_state.pack(fill="both", expand=True)
            else:
                empty_state = EmptyState(
                    self.scrollable_frame,
                    "暂无记录",
                    "请点击右上角「新增记录」开始添加"
                )
                empty_state.pack(fill="both", expand=True)
            
            self._force_update_scrollregion()
            return
        
        cards_container = tk.Frame(self.scrollable_frame, bg=COLORS["bg_content"])
        cards_container.pack(fill="x")
        
        for i, record in enumerate(records):
            card_wrapper = tk.Frame(cards_container, bg=COLORS["bg_content"])
            card_wrapper.pack(fill="x", pady=(0, 12))
            
            card = RecordCard(
                card_wrapper,
                record,
                on_view=self._view_record,
                on_edit=self._edit_record,
                on_delete=self._delete_record,
                on_return=self._return_record
            )
            card.pack(anchor="w")
        
        self._force_update_scrollregion()
    
    def _refresh_data(self):
        self._refresh_stats()
        self._refresh_records()
    
    def _go_to_overview(self):
        self.filter_vars["type_filter"].set("全部")
        self.filter_vars["item_filter"].set("全部")
        self.filter_vars["status_filter"].set("全部")
        self.search_entry.delete(0, "end")
        self.search_entry.insert(0, "搜索物品名称、地点、联系人...")
        self.search_entry.configure(fg=COLORS["text_muted"])
        self._refresh_records()
    
    def _filter_by_type(self, record_type: str):
        self.filter_vars["type_filter"].set(record_type)
        self._refresh_records()
    
    def _add_record(self):
        def on_save(record_data):
            record = Record(
                id="",
                created_at="",
                **record_data
            )
            self.data_store.add_record(record)
            self._refresh_data()
            ToastDialog(self.root, "保存成功", "success")
        
        dialog = FormDialog(
            self.root,
            title="新增记录",
            on_save=on_save
        )
        self.root.wait_window(dialog)
    
    def _view_record(self, record: Record):
        DetailDialog(self.root, record)
    
    def _edit_record(self, record: Record):
        def on_save(record_data):
            self.data_store.update_record(record.id, **record_data)
            self._refresh_data()
            ToastDialog(self.root, "保存成功", "success")
        
        dialog = FormDialog(
            self.root,
            title="编辑记录",
            record=record,
            on_save=on_save
        )
        self.root.wait_window(dialog)
    
    def _delete_record(self, record: Record):
        def on_confirm():
            self.data_store.delete_record(record.id)
            self._refresh_data()
            ToastDialog(self.root, "删除成功", "success")
        
        DeleteConfirmDialog(self.root, record, on_confirm=on_confirm)
    
    def _return_record(self, record: Record):
        self.data_store.update_record(record.id, status="已归还")
        self._refresh_data()
        ToastDialog(self.root, "已标记为已归还", "success")


def main():
    root = tk.Tk()
    
    style = ttk.Style()
    style.theme_use('clam')
    
    style.configure('TCombobox',
                    fieldbackground=COLORS["bg_content"],
                    background=COLORS["bg_card"],
                    foreground=COLORS["text_primary"],
                    bordercolor=COLORS["border"],
                    lightcolor=COLORS["border"],
                    darkcolor=COLORS["border"])
    
    style.map('TCombobox',
              fieldbackground=[('readonly', COLORS["bg_content"])],
              background=[('readonly', COLORS["bg_card"])],
              foreground=[('readonly', COLORS["text_primary"])])
    
    app = MainApplication(root)
    root.mainloop()


if __name__ == "__main__":
    main()
