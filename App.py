
import re
import customtkinter as ctk
from ServerInventory import ServerInventory


ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


COLORS = {
    "bg_root":      "#EFF3F8",
    "bg_panel":     "#FFFFFF",
    "bg_card":      "#FFFFFF",
    "bg_card_alt":  "#F8FAFD",
    "bg_header":    "#1E3A5F",
    "accent":       "#2563EB",
    "accent_hover": "#1D4ED8",
    "danger":       "#DC2626",
    "danger_hover": "#B91C1C",
    "success":      "#16A34A",
    "warning":      "#D97706",
    "text_primary": "#1E293B",
    "text_muted":   "#64748B",
    "text_header":  "#FFFFFF",
    "border":       "#CBD5E1",
    "dot_on":       "#16A34A",
    "dot_off":      "#DC2626",
    "shadow":       "#E2E8F0",
    "insert_bg":    "#EFF6FF",
}

# Regex: simple IPv4 validation
_IP_PATTERN = re.compile(
    r"^((25[0-5]|2[0-4]\d|[01]?\d\d?)\.){3}(25[0-5]|2[0-4]\d|[01]?\d\d?)$"
)


def _valid_ip(ip: str) -> bool:
    return bool(_IP_PATTERN.match(ip.strip()))


# ---------------------------------------------------------------------------
# ServerCard widget
# ---------------------------------------------------------------------------

class ServerCard(ctk.CTkFrame):
    """
    A single card row that renders one ServerNode.

    Callbacks
    ---------
    on_toggle(index)  – called when the user clicks Apagar/Encender.
    on_remove(index)  – called when the user clicks Eliminar.
    """

    def __init__(self, master, index: int, name: str, ip: str, active: bool,
                 on_toggle, on_remove, **kwargs):
        super().__init__(master, fg_color=COLORS["bg_card"],
                        corner_radius=10, border_width=1,
                         border_color=COLORS["border"], **kwargs)

        self._index = index
        self._on_toggle = on_toggle
        self._on_remove = on_remove

        self.grid_columnconfigure(1, weight=1)

        # -- Index badge --
        self._badge = ctk.CTkLabel(
            self, text=f"#{index + 1}",
            width=36, height=36,
            fg_color=COLORS["bg_header"], text_color=COLORS["text_header"],
            corner_radius=8, font=ctk.CTkFont(size=12, weight="bold")
        )
        self._badge.grid(row=0, column=0, rowspan=2, padx=(10, 8), pady=10)

        # -- Name --
        self._lbl_name = ctk.CTkLabel(
            self, text=name,
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=COLORS["text_primary"],
            anchor="w"
        )
        self._lbl_name.grid(row=0, column=1, sticky="w", padx=(0, 8), pady=(10, 1))

        # -- IP --
        self._lbl_ip = ctk.CTkLabel(
            self, text=ip,
            font=ctk.CTkFont(family="Courier New", size=12),
            text_color=COLORS["text_muted"],
            anchor="w"
        )
        self._lbl_ip.grid(row=1, column=1, sticky="w", padx=(0, 8), pady=(1, 10))

        # -- Status dot + label --
        self._status_frame = ctk.CTkFrame(self, fg_color="transparent")
        self._status_frame.grid(row=0, column=2, rowspan=2, padx=8)

        self._dot = ctk.CTkLabel(
            self._status_frame, text="●",
            font=ctk.CTkFont(size=18),
            width=24
        )
        self._dot.pack(side="left", padx=(0, 4))

        self._lbl_status = ctk.CTkLabel(
            self._status_frame, text="",
            font=ctk.CTkFont(size=11, weight="bold"),
            width=64
        )
        self._lbl_status.pack(side="left")

        # -- Toggle button --
        self._btn_toggle = ctk.CTkButton(
            self, text="", width=100, height=32,
            corner_radius=8, border_width=1,
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._handle_toggle
        )
        self._btn_toggle.grid(row=0, column=3, rowspan=2, padx=4)

        # -- Remove button --
        self._btn_remove = ctk.CTkButton(
            self, text="✕", width=32, height=32,
            corner_radius=8,
            fg_color=COLORS["danger"], hover_color=COLORS["danger_hover"],
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._handle_remove
        )
        self._btn_remove.grid(row=0, column=4, rowspan=2, padx=(4, 10))

        # Apply initial state
        self.refresh_status(active)

    # ------------------------------------------------------------------
    def refresh_status(self, active: bool) -> None:
        
        if active:
            self._dot.configure(text_color=COLORS["dot_on"])
            self._lbl_status.configure(text="Activo", text_color=COLORS["dot_on"])
            self._btn_toggle.configure(
                text="Apagar",
                fg_color=COLORS["warning"],
                hover_color="#B45309",
                text_color="#FFFFFF",
                border_color=COLORS["warning"]
            )
            self.configure(fg_color=COLORS["bg_card"])
        else:
            self._dot.configure(text_color=COLORS["dot_off"])
            self._lbl_status.configure(text="Inactivo", text_color=COLORS["dot_off"])
            self._btn_toggle.configure(
                text="Encender",
                fg_color=COLORS["success"],
                hover_color="#15803D",
                text_color="#FFFFFF",
                border_color=COLORS["success"]
            )
            self.configure(fg_color=COLORS["bg_card_alt"])

    def _handle_toggle(self):
        self._on_toggle(self._index)

    def _handle_remove(self):
        self._on_remove(self._index)


class App(ctk.CTk):

    def __init__(self):
        super().__init__()
        self.title("Gestor de Inventario de Servidores")
        self.geometry("1080x700")
        self.minsize(900, 560)
        self.configure(fg_color=COLORS["bg_root"])

        self._inventory = ServerInventory()

        
        self._seed_demo_data()

        
        self._build_header()
        self._build_main()
        self._build_status_bar()

        
        self.refresh_cards()


    def _seed_demo_data(self):
        self._inventory.append("Web-Produccion-01", "192.168.1.10", active=True)
        self._inventory.append("Base-Datos-01",     "192.168.1.20", active=True)
        self._inventory.append("Cache-Redis-01",    "192.168.1.30", active=False)
        self._inventory.append("Load-Balancer-01",  "192.168.1.40", active=True)
        self._inventory.append("Backup-Storage-01", "192.168.1.50", active=False)


    def _build_header(self):
        header = ctk.CTkFrame(self, fg_color=COLORS["bg_header"],
                            corner_radius=0, height=64)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        ctk.CTkLabel(
            header,
            text="⬡  Gestor de Inventario de Servidores",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=COLORS["text_header"]
        ).pack(side="left", padx=24, pady=16)

        ctk.CTkLabel(
            header,
            text="Lista Doblemente Enlazada · Python",
            font=ctk.CTkFont(size=11),
            text_color="#94A3B8"
        ).pack(side="right", padx=24)

    def _build_main(self):
        main = ctk.CTkFrame(self, fg_color="transparent")
        main.pack(fill="both", expand=True, padx=16, pady=(12, 0))
        main.grid_columnconfigure(1, weight=1)
        main.grid_rowconfigure(0, weight=1)

        self._build_left_panel(main)
        self._build_right_panel(main)

    def _build_left_panel(self, parent):
        panel = ctk.CTkFrame(parent, fg_color=COLORS["bg_panel"],
                            corner_radius=12, border_width=1,
                            border_color=COLORS["border"], width=300)
        panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        panel.grid_propagate(False)
        panel.grid_columnconfigure(0, weight=1)

        # --- Section: Añadir ---
        self._section_label(panel, "Añadir Servidor", row=0)

        self._ent_name = self._labeled_entry(panel, "Nombre del servidor", row=1)
        self._ent_ip   = self._labeled_entry(panel, "Dirección IP  (ej. 192.168.1.100)", row=3)

        self._var_active = ctk.BooleanVar(value=True)
        chk = ctk.CTkCheckBox(
            panel, text="Iniciar como Activo",
            variable=self._var_active,
            font=ctk.CTkFont(size=12),
            text_color=COLORS["text_primary"],
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"]
        )
        chk.grid(row=5, column=0, padx=16, pady=(4, 8), sticky="w")

        # Append / Prepend
        btn_frame = ctk.CTkFrame(panel, fg_color="transparent")
        btn_frame.grid(row=6, column=0, padx=16, pady=(0, 4), sticky="ew")
        btn_frame.grid_columnconfigure((0, 1), weight=1)

        self._make_btn(btn_frame, "Agregar al final", self._on_append,
                    COLORS["accent"], COLORS["accent_hover"], col=0)
        self._make_btn(btn_frame, "Agregar al inicio", self._on_prepend,
                    "#475569", "#334155", col=1)

        # --- Section: Insertar en posición ---
        self._section_label(panel, "Insertar en Posición", row=7)

        self._ent_ins_name = self._labeled_entry(panel, "Nombre", row=8)
        self._ent_ins_ip   = self._labeled_entry(panel, "Dirección IP", row=10)
        self._ent_ins_idx  = self._labeled_entry(panel, "Posición (índice desde 0)", row=12)

        ins_frame = ctk.CTkFrame(panel, fg_color=COLORS["insert_bg"],
                                corner_radius=8, border_width=1,
                            border_color="#BFDBFE")
        ins_frame.grid(row=14, column=0, padx=16, pady=(4, 8), sticky="ew")

        self._make_btn(ins_frame, "Insertar en posición", self._on_insert,
                    COLORS["accent"], COLORS["accent_hover"], col=0, padx=12, pady=8)

        # --- Section: Mensaje de error / info ---
        self._lbl_msg = ctk.CTkLabel(
            panel, text="", wraplength=260,
            font=ctk.CTkFont(size=11),
            text_color=COLORS["danger"]
        )
        self._lbl_msg.grid(row=15, column=0, padx=16, pady=(0, 12), sticky="w")

    def _build_right_panel(self, parent):
        panel = ctk.CTkFrame(parent, fg_color=COLORS["bg_panel"],
                            corner_radius=12, border_width=1,
                            border_color=COLORS["border"])
        panel.grid(row=0, column=1, sticky="nsew")
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_rowconfigure(1, weight=1)

        # Sub-header
        subhdr = ctk.CTkFrame(panel, fg_color=COLORS["bg_root"],
                            corner_radius=8, height=44)
        subhdr.grid(row=0, column=0, sticky="ew", padx=12, pady=(12, 0))
        subhdr.pack_propagate(False)
        subhdr.grid_columnconfigure(0, weight=1)

        self._lbl_list_title = ctk.CTkLabel(
            subhdr, text="Servidores registrados",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=COLORS["text_primary"]
        )
        self._lbl_list_title.pack(side="left", padx=12, pady=10)

        # Scrollable card container
        self._scroll = ctk.CTkScrollableFrame(
            panel, fg_color="transparent",
            scrollbar_button_color=COLORS["border"],
            scrollbar_button_hover_color=COLORS["accent"]
        )
        self._scroll.grid(row=1, column=0, sticky="nsew", padx=12, pady=12)
        self._scroll.grid_columnconfigure(0, weight=1)

        # Empty-state label (shown when list is empty)
        self._lbl_empty = ctk.CTkLabel(
            self._scroll,
            text="No hay servidores registrados.\nAgrega uno usando el formulario.",
            font=ctk.CTkFont(size=13),
            text_color=COLORS["text_muted"]
        )

    def _build_status_bar(self):
        bar = ctk.CTkFrame(self, fg_color=COLORS["bg_panel"],
                        corner_radius=0, height=40,
                        border_width=1, border_color=COLORS["border"])
        bar.pack(fill="x", side="bottom")
        bar.pack_propagate(False)

        self._lbl_total   = self._stat_label(bar, "Total: 0")
        self._lbl_active  = self._stat_label(bar, "Activos: 0",  COLORS["dot_on"])
        self._lbl_offline = self._stat_label(bar, "Inactivos: 0", COLORS["dot_off"])

        ctk.CTkLabel(
            bar, text="● Lista Doblemente Enlazada",
            font=ctk.CTkFont(size=10),
            text_color="#94A3B8"
        ).pack(side="right", padx=16)

    # ------------------------------------------------------------------
    # UI helpers
    # ------------------------------------------------------------------

    def _section_label(self, parent, text: str, row: int):
        ctk.CTkLabel(
            parent, text=text,
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=COLORS["text_muted"],
            anchor="w"
        ).grid(row=row, column=0, padx=16, pady=(14, 2), sticky="w")

    def _labeled_entry(self, parent, placeholder: str, row: int) -> ctk.CTkEntry:
        entry = ctk.CTkEntry(
            parent, placeholder_text=placeholder,
            font=ctk.CTkFont(size=12),
            border_color=COLORS["border"],
            fg_color="#F8FAFC",
            text_color=COLORS["text_primary"],
            height=34
        )
        entry.grid(row=row, column=0, padx=16, pady=(0, 2), sticky="ew")
        return entry

    def _make_btn(self, parent, text: str, cmd, fg: str, hover: str,
                col: int = 0, padx: int = 4, pady: int = 4):
        btn = ctk.CTkButton(
            parent, text=text, command=cmd,
            fg_color=fg, hover_color=hover,
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=12, weight="bold"),
            corner_radius=8, height=34
        )
        btn.grid(row=0, column=col, padx=padx, pady=pady, sticky="ew")
        return btn

    def _stat_label(self, bar, text: str, color: str = None) -> ctk.CTkLabel:
        color = color or COLORS["text_muted"]
        lbl = ctk.CTkLabel(
            bar, text=text,
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=color
        )
        lbl.pack(side="left", padx=16, pady=10)
        return lbl

    def _show_msg(self, text: str, error: bool = True):
        self._lbl_msg.configure(
            text=text,
            text_color=COLORS["danger"] if error else COLORS["success"]
        )
        # Clear message after 3 seconds
        self.after(3000, lambda: self._lbl_msg.configure(text=""))

    def _ip_exists_in_inventory(self, ip: str) -> bool:
        """Verifica si una IP ya existe en el inventario."""
        current = self._inventory.head
        while current:
            if current.ip == ip:
                return True
            current = current.next
        return False

    def _collect_add_fields(self) -> tuple[str, str, bool] | None:
        name = self._ent_name.get().strip()
        ip   = self._ent_ip.get().strip()
        active = self._var_active.get()

        if not name:
            self._show_msg("El nombre del servidor no puede estar vacío.")
            return None
        if not _valid_ip(ip):
            self._show_msg("La dirección IP no es válida.")
            return None
        if self._ip_exists_in_inventory(ip):
            self._show_msg(f"Ya existe un servidor con la IP {ip}.")
            return None
        return name, ip, active

    def _clear_add_fields(self):
        self._ent_name.delete(0, "end")
        self._ent_ip.delete(0, "end")

    def _clear_insert_fields(self):
        self._ent_ins_name.delete(0, "end")
        self._ent_ins_ip.delete(0, "end")
        self._ent_ins_idx.delete(0, "end")

    # ------------------------------------------------------------------
    # Card rendering
    # ------------------------------------------------------------------

    def refresh_cards(self):
        """Destroy all existing cards and rebuild from the inventory."""
        for widget in self._scroll.winfo_children():
            widget.destroy()

        # Recorrer manualmente la lista doble enlazada
        current = self._inventory.head
        i = 0
        
        if current is None:
            self._lbl_empty = ctk.CTkLabel(
                self._scroll,
                text="No hay servidores registrados.\nAgrega uno usando el formulario.",
                font=ctk.CTkFont(size=13),
                text_color=COLORS["text_muted"]
            )
            self._lbl_empty.grid(row=0, column=0, pady=40)
        else:
            while current:
                card = ServerCard(
                    self._scroll,
                    index=i,
                    name=current.name,
                    ip=current.ip,
                    active=current.active,
                    on_toggle=self._on_toggle,
                    on_remove=self._on_remove
                )
                card.grid(row=i, column=0, sticky="ew", pady=(0, 8))
                current = current.next
                i += 1

        self._update_status_bar()

    def _count_active_in_inventory(self) -> int:
        """Cuenta cuántos servidores están activos."""
        count = 0
        current = self._inventory.head
        while current:
            if current.active:
                count += 1
            current = current.next
        return count

    def _update_status_bar(self):
        total   = self._inventory.length
        active  = self._count_active_in_inventory()
        offline = total - active

        self._lbl_total.configure(text=f"Total: {total}")
        self._lbl_active.configure(text=f"Activos: {active}")
        self._lbl_offline.configure(text=f"Inactivos: {offline}")
        self._lbl_list_title.configure(
            text=f"Servidores registrados  ({total})"
        )

    # ------------------------------------------------------------------
    # Event handlers
    # ------------------------------------------------------------------

    def _on_append(self):
        fields = self._collect_add_fields()
        if fields is None:
            return
        name, ip, active = fields
        self._inventory.append(name, ip, active)
        self._clear_add_fields()
        self.refresh_cards()
        self._show_msg(f"'{name}' agregado al final.", error=False)

    def _on_prepend(self):
        fields = self._collect_add_fields()
        if fields is None:
            return
        name, ip, active = fields
        self._inventory.prepend(name, ip, active)
        self._clear_add_fields()
        self.refresh_cards()
        self._show_msg(f"'{name}' agregado al inicio.", error=False)

    def _on_insert(self):
        name = self._ent_ins_name.get().strip()
        ip   = self._ent_ins_ip.get().strip()
        idx_str = self._ent_ins_idx.get().strip()

        if not name:
            self._show_msg("El nombre del servidor no puede estar vacío.")
            return
        if not _valid_ip(ip):
            self._show_msg("La dirección IP no es válida.")
            return
        if self._ip_exists_in_inventory(ip):
            self._show_msg(f"Ya existe un servidor con la IP {ip}.")
            return
        try:
            idx = int(idx_str)
            if idx < 0:
                raise ValueError
        except ValueError:
            self._show_msg("La posición debe ser un número entero mayor o igual a 0.")
            return

        self._inventory.insert(idx, name, ip)
        self._clear_insert_fields()
        self.refresh_cards()
        self._show_msg(f"'{name}' insertado en la posición {idx}.", error=False)

    def _on_toggle(self, index: int):
        # Acceder directo al nodo y cambiar su estado
        try:
            node = self._inventory._traverse_to_index(index)
            node.active = not node.active
            self.refresh_cards()
        except IndexError:
            pass

    def _on_remove(self, index: int):
        removed = self._inventory.remove(index)
        self.refresh_cards()
        self._show_msg(f"'{removed.name}' eliminado.", error=False)

# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    app = App()
    app.mainloop()