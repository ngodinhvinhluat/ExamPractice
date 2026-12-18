"""Generate knowledge/diagrams/*.svg. Run: python3 tools/make_diagrams.py

Each diagram is referenced from a note as ![caption](diagrams/<name>.svg);
build_data inlines the SVG so it follows the page theme.
"""
from pathlib import Path

from diagram_lib import D

OUT = Path(__file__).resolve().parent.parent / "knowledge" / "diagrams"
ALL = []


def diagram(fn):
    ALL.append(fn)
    return fn


# ---------------------------------------------------------------- 01 VM sizing
@diagram
def vm_series():
    d = D("vm-series", 760, 360, "Chọn dòng VM theo workload: văn phòng chọn D, ngốn RAM chọn E, nặng CPU chọn F, đồ họa chọn NV, dev/test thất thường chọn B")
    d.box(20, 150, 150, 60, "Workload của\nngười dùng?", "plain")
    rows = [
        ("Văn phòng: Office, Teams, web", "D-series", "Dsv5, Dasv5 · 1 vCPU : 4 GB", "ac"),
        ("Ngốn RAM: phân tích, nhiều tab", "E-series", "Esv5 · 1 vCPU : 8 GB", ""),
        ("Nặng CPU: build, tính toán", "F-series", "Fsv2 · 1 vCPU : 2 GB", ""),
        ("Đồ họa: CAD, render, video", "NV-series", "GPU cho VDI (không phải NC/ND)", ""),
        ("Dev/test, tải thất thường", "B-series", "tích CPU credit khi rảnh", ""),
    ]
    for i, (cond, ser, note, k) in enumerate(rows):
        y = 20 + i * 66
        cy = y + 24
        d.line([(170, 180), (200, 180), (200, cy), (236, cy)])
        d.box(240, y, 230, 48, None, "plain")
        d.text(355, cy + 5, cond, "t", 12.5)
        d.line([(470, cy), (516, cy)], k)
        d.box(520, y, 220, 48, ser, k, note)
    return d


# ---------------------------------------------------------------- 02 licensing
@diagram
def license_layers():
    d = D("license-layers", 760, 336, "Chi phí AVD gồm hai lớp tách biệt: quyền truy cập theo loại người dùng và OS của host, cộng hạ tầng Azure trả theo mức dùng; dịch vụ AVD miễn phí")
    d.frame(20, 14, 720, 192, "Lớp 1 · Quyền truy cập (license)", "ac")
    d.text(270, 52, "Host Windows 10/11 (Enterprise, multi-session)", "tm", 12, weight="600")
    d.text(585, 52, "Host Windows Server", "tm", 12, weight="600")
    d.text(90, 98, "Nhân viên", "t", 13, weight="600")
    d.text(90, 114, "nội bộ", "t", 13, weight="600")
    d.text(90, 168, "Người dùng", "t", 13, weight="600")
    d.text(90, 184, "bên ngoài", "t", 13, weight="600")
    d.box(160, 70, 220, 56, "M365 E3/E5/F3/BP", "ac", "hoặc Windows Enterprise E3/E5")
    d.box(160, 140, 220, 56, "Per-user access pricing", "warn", "bật ở cấp subscription")
    d.box(400, 70, 320, 126, "RDS CAL + Software Assurance", "", "cho cả nội bộ lẫn bên ngoài\n(quyền Windows client không dùng được)")
    d.frame(20, 222, 720, 64, "Lớp 2 · Hạ tầng Azure (luôn trả, kể cả người dùng ngoài)")
    for i, t in enumerate(["Compute (VM)", "Đĩa + Storage", "Networking"]):
        d.box(384 + i * 120, 236, 110, 40, t, "plain", size=12.5)
    d.text(20, 308, "Dịch vụ AVD (broker, gateway, web client): miễn phí.", "tm", 12, "start")
    d.text(20, 324, "VM phải đặt LicenseType = Windows_Client để không bị tính thêm phí Windows trong giá VM.", "tm", 12, "start")
    return d


# ---------------------------------------------------------------- 03 host pools
@diagram
def avd_objects():
    d = D("avd-objects", 760, 300, "Người dùng được gán vào application group; app group đăng ký vào workspace để hiện trong feed và trỏ tới host pool chứa các session host")
    d.box(20, 110, 120, 70, "Người dùng\n/ nhóm", "plain")
    d.frame(190, 20, 230, 250, "Workspace (feed của client)")
    d.box(210, 60, 190, 74, "Desktop app group", "ac", "tối đa 1 / host pool")
    d.box(210, 170, 190, 74, "RemoteApp app group", "", "có thể nhiều nhóm")
    d.line([(140, 135), (175, 135), (175, 97), (206, 97)], "ac")
    d.lines(80, 204, ["gán role", "Desktop", "Virtualization User"], "ta", 11.5)
    d.line([(175, 135), (175, 207), (206, 207)], "ac")
    d.frame(480, 20, 260, 250, "Host pool (1 region, 1 image)")
    d.line([(400, 97), (440, 97), (440, 145), (476, 145)], "", label="thuộc", at=(452, 138))
    d.line([(400, 207), (440, 207), (440, 145)], "", arrow=False)
    for i in range(3):
        d.box(500, 54 + i * 70, 220, 56, f"Session host {i + 1}", "plain", "AVD Agent + Boot Loader")
    return d


# ---------------------------------------------------------------- 04 scaling
@diagram
def scaling_day():
    W, H = 760, 330
    d = D("scaling-day", W, H, "Một ngày của scaling plan: ramp-up bật sẵn tối thiểu 20% host, peak bật thêm theo tải, ramp-down dồn phiên rồi tắt host, off-peak chỉ giữ ít host")
    x0, x1, y0, y1 = 60, 740, 40, 260
    hx = lambda h: x0 + (x1 - x0) * h / 24
    phases = [(0, 7, "Off-peak", "depth-first", ""), (7, 9, "Ramp-up", "breadth-first", "ac"), (9, 17, "Peak", "breadth-first", "ok"),
              (17, 19, "Ramp-down", "depth-first", "warn"), (19, 24, "Off-peak", "depth-first", "")]
    for a, b, name, lb, k in phases:
        d.rect(hx(a), y0, hx(b) - hx(a), y1 - y0, k or "plain", rx=0)
        d.text((hx(a) + hx(b)) / 2, y0 - 22, name, {"": "tm", "ac": "ta", "ok": "tok", "warn": "twarn"}[k], 12.5, weight="600")
        d.text((hx(a) + hx(b)) / 2, y0 - 8, lb, "tm", 11)
    hosts = [1] * 7 + [4, 6, 10, 13, 14, 14, 13, 14, 14, 12, 7, 3, 1, 1, 1, 1, 1]  # per hour, of 20
    vy = lambda v: y1 - (y1 - y0) * v / 20
    pts = []
    for h, v in enumerate(hosts):
        pts += [(hx(h), vy(v)), (hx(h + 1), vy(v))]
    d.line(pts, "ac", arrow=False, width=2.5)
    sess = [0, 0, 0, 0, 0, 0, 2, 12, 35, 60, 75, 80, 70, 78, 80, 76, 60, 30, 10, 4, 2, 1, 0, 0, 0]
    sp = [(hx(h), vy(v / 100 * 16)) for h, v in enumerate(sess)]
    d.line(sp, "", arrow=False, dash=True, width=1.5)
    for v in (0, 4, 10, 20):
        d.text(x0 - 8, vy(v) + 4, str(v), "tm", 11, "end")
    for h in range(0, 25, 3):
        d.text(hx(h), y1 + 16, f"{h}h", "tm", 11)
    d.text(hx(7) - 6, vy(4) + 4, "min 20% × 20 = 4 host", "ta", 11.5, "end", halo=True)
    d.line([(x0, 300), (x0 + 30, 300)], "ac", arrow=False, width=2.5)
    d.text(x0 + 38, 304, "Số host đang chạy (trên 20 host của pool)", "t", 12, "start")
    d.line([(420, 300), (450, 300)], "", arrow=False, dash=True)
    d.text(458, 304, "Số phiên người dùng", "t", 12, "start")
    return d


@diagram
def startvm():
    d = D("startvm", 760, 220, "Start VM on Connect chỉ bật VM đang tắt khi các host đang chạy hết chỗ: max 5 phiên, Host1 có 3, Host2 có 2, nên người thứ 6 mới làm Host3 khởi động")
    for i, (name, used, on) in enumerate([("Host1", 3, True), ("Host2", 2, True), ("Host3", 0, False)]):
        x = 30 + i * 250
        d.box(x, 20, 200, 130, None, "plain" if on else "", dash=not on)
        d.text(x + 100, 44, name + (" · đang chạy" if on else " · deallocated"), "t" if on else "tm", 13, weight="600")
        for s in range(5):
            filled = s < used
            k = "ac" if filled else "plain"
            d.rect(x + 18 + s * 34, 66, 28, 28, k if on else "", rx=5, dash=not on)
        d.text(x + 100, 122, f"{used}/5 phiên" if on else "không tốn tiền compute", "tm", 12)
    d.text(30, 186, "Còn trống 2 + 3 = 5 chỗ trên Host1, Host2 → người dùng thứ 1–5 vào các host đang chạy.", "t", 12.5, "start")
    d.text(30, 206, "Người dùng thứ 6 không còn chỗ → AVD (service principal, role Power On Contributor) bật Host3.", "ta", 12.5, "start", "600")
    return d


# ---------------------------------------------------------------- 05 network
@diagram
def reverse_connect():
    d = D("reverse-connect", 760, 330, "Reverse connect: client và session host đều kết nối ra gateway của Microsoft qua 443, host không cần cổng inbound; RDP Shortpath thêm đường UDP trực tiếp giữa client và host")
    d.text(20, 22, "Mặc định: reverse connect (TCP)", "t", 13, "start", "600")
    d.box(20, 50, 140, 70, "Client", "plain", "Windows App,\nweb client")
    d.frame(250, 36, 240, 100, "Microsoft (PaaS)")
    d.box(270, 62, 95, 60, "Broker", "", "xác thực,\nchọn host", size=12.5)
    d.box(377, 62, 95, 60, "Gateway", "", "chuyển tiếp\nRDP", size=12.5)
    d.frame(580, 36, 160, 100, "VNet của bạn")
    d.box(598, 62, 124, 60, "Session host", "plain", "không public IP")
    d.line([(160, 85), (266, 85)], "", label="HTTPS 443", at=(212, 77))
    d.line([(598, 92), (476, 92)], "ac", label="443 outbound", at=(537, 84))
    d.text(537, 112, "agent tự gọi ra", "ta", 11)
    d.text(537, 158, "NSG không cần mở cổng inbound 3389", "tm", 11.5)

    d.text(20, 200, "RDP Shortpath (UDP): sau khi broker ghép nối, dữ liệu RDP đi thẳng", "t", 13, "start", "600")
    d.box(20, 224, 140, 70, "Client", "plain")
    d.box(598, 224, 124, 70, "Session host", "plain")
    d.box(320, 222, 120, 34, "Broker / Gateway", "", size=12)
    d.line([(160, 236), (316, 236)], "", dash=True, label="khởi tạo", at=(238, 230))
    d.line([(444, 236), (594, 236)], "", dash=True, start=True, arrow=True)
    d.line([(164, 278), (594, 278)], "ok", start=True, width=2.5,
           label="UDP 3390 (managed: VPN/ExpressRoute) · STUN/TURN (public)", at=(379, 272))
    d.text(379, 312, "Web client không hỗ trợ Shortpath · QoS (DSCP 46) cần Shortpath trước", "tm", 11.5)
    return d


@diagram
def outbound():
    d = D("outbound", 760, 270, "Lọc lưu lượng ra: UDR 0.0.0.0/0 đẩy lưu lượng từ subnet session host qua Azure Firewall với FQDN tag; Azure Files đi qua private endpoint trong VNet")
    d.frame(20, 20, 300, 230, "Spoke VNet · subnet session host")
    d.box(40, 60, 130, 60, "Session host", "plain")
    d.box(40, 160, 130, 60, "Private endpoint", "ok", "IP private của\nAzure Files")
    d.box(200, 60, 100, 60, "UDR", "", "0.0.0.0/0 →\nfirewall", size=12.5)
    d.line([(170, 90), (196, 90)])
    d.line([(105, 120), (105, 156)], "ok", label="SMB 445", at=(140, 142))
    d.frame(370, 20, 170, 230, "Hub VNet")
    d.box(380, 60, 150, 70, "Azure Firewall", "ac", "FQDN tag\nWindowsVirtualDesktop")
    d.text(455, 160, "network rule FQDN", "tm", 11)
    d.text(455, 174, "cần bật DNS Proxy", "tm", 11)
    d.line([(300, 90), (376, 90)], "", label="peering", at=(338, 82))
    d.box(590, 40, 150, 50, "Endpoint AVD", "ok", "cho phép")
    d.box(590, 110, 150, 50, "Internet khác", "bad", "chặn")
    d.box(590, 180, 150, 50, "Azure Files", "", "privatelink.file.core…", size=12.5)
    d.line([(530, 80), (586, 65)], "ok")
    d.line([(530, 110), (586, 135)], "bad")
    d.line([(170, 205), (586, 205)], "ok", dash=True, label="backbone Microsoft, không ra Internet", at=(380, 199))
    return d


# ---------------------------------------------------------------- 06 identity
@diagram
def join_types():
    d = D("join-types", 760, 330, "Ba kiểu join: host join AD DS chỉ cho user hybrid; host join Entra Domain Services cho cả user cloud-only khi đã có password hash; host Entra joined cho user Entra (kể cả guest) với role Virtual Machine User Login")
    d.box(20, 20, 180, 60, "AD DS on-prem", "plain", "DC, user tạo ở on-prem")
    d.box(290, 20, 180, 60, "Microsoft Entra ID", "ac", "user hybrid + cloud-only")
    d.box(560, 20, 180, 60, "Entra Domain Services", "plain", "managed domain")
    d.line([(200, 50), (286, 50)], "ac", label="Entra Connect", at=(243, 42))
    d.line([(470, 50), (556, 50)], "", label="sync 1 chiều", at=(513, 42))
    d.text(513, 100, "cần password hash", "tm", 11)
    rows = [
        (10, "Host join AD DS", "Đăng nhập được:", "user hybrid (synced)", "cloud-only, guest: không", ""),
        (280, "Host Entra joined", "Đăng nhập được:", "hybrid, cloud-only, guest", "cần role VM User Login", "ac"),
        (550, "Host join Entra DS", "Đăng nhập được:", "user hybrid + cloud-only", "cloud-only cũ: đổi mật khẩu", ""),
    ]
    for x, t, a, b, c, k in rows:
        d.line([(x + 100, 80), (x + 100, 146)], k, label="join", at=(x + 108, 118), anchor="start")
        d.box(x, 150, 200, 44, t, k or "plain")
        d.lines(x + 100, 222, [a, b], "t", 12.5)
        d.text(x + 100, 254, c, "tbad" if "không" in c else "tm", 12)
    d.text(20, 300, "GPO: AD DS dùng GPO domain · Entra DS dùng AADDC Computers / AADDC Users · Entra joined dùng Intune", "tm", 12, "start")
    d.text(20, 318, "FSLogix trên Azure Files: AD DS auth · Entra DS auth · Entra Kerberos (tương ứng ba cột)", "tm", 12, "start")
    return d


@diagram
def ca_timeline():
    d = D("ca-timeline", 760, 200, "Sign-in frequency 4 giờ: lần subscribe đầu hỏi MFA, kết nối lại trong 4 giờ không hỏi, quá 4 giờ thì hỏi lại")
    x0, x1 = 70, 720
    hx = lambda h: x0 + (x1 - x0) * h / 8
    d.rect(hx(0), 70, hx(4) - hx(0), 30, "ok", rx=4)
    d.text((hx(0) + hx(4)) / 2, 90, "trong sign-in frequency (4 giờ): không hỏi lại", "tok", 12)
    d.rect(hx(4), 70, hx(8) - hx(4), 30, "warn", rx=4)
    d.text((hx(4) + hx(8)) / 2, 90, "quá hạn: phải xác thực lại", "twarn", 12)
    for h in range(0, 9):
        d.text(hx(h), 120, f"{h}h", "tm", 11)
    for h, t, k in [(0, "Subscribe feed\n→ hỏi MFA", "ac"), (1.5, "Kết nối desktop\n→ không hỏi", "ok"), (3.5, "Kết nối lại\n→ không hỏi", "ok"), (5, "Kết nối\n→ hỏi MFA", "warn")]:
        d.line([(hx(h), 30 + 22), (hx(h), 70)], k, arrow=True)
        d.lines(hx(h), 22, t.split("\n"), {"ac": "ta", "ok": "tok", "warn": "twarn"}[k], 11.5)
    d.text(40, 160, "Policy: Target resources = Azure Virtual Desktop · Grant = Require MFA · Session = Sign-in frequency 4 giờ.", "t", 12.5, "start")
    d.text(40, 180, "Ứng dụng không nằm trong Target resources (ví dụ Exchange Online) thì policy này không áp dụng.", "tm", 12, "start")
    return d


# ---------------------------------------------------------------- 07 RBAC
@diagram
def rbac_scope():
    d = D("rbac-scope", 760, 330, "Role AVD gắn đúng đối tượng: người dùng cuối nhận Desktop Virtualization User trên app group, admin nhận Contributor/Operator trên host pool, app group hoặc workspace; service principal AVD nhận Power On (Off) Contributor để bật tắt VM")
    d.frame(20, 20, 720, 290, "Subscription / Resource group · Desktop Virtualization Contributor (toàn bộ AVD) · Reader (xem)")
    cols = [
        (40, "Workspace", ["Workspace Contributor"], ""),
        (215, "Application group", ["Application Group Contributor", "+ User Access Administrator", "   (để gán user)"], ""),
        (390, "Host pool", ["Host Pool Contributor", "(RDP Properties, token)", "Session Host Operator", "(drain mode, xóa host)"], ""),
        (565, "Session host (VM)", ["Virtual Machine Contributor", "(tạo VM)", "VM User Login", "(host Entra joined)"], ""),
    ]
    for x, t, roles, k in cols:
        d.box(x, 50, 160, 40, t, "plain")
        for i, r in enumerate(roles):
            d.text(x + 80, 112 + i * 15, r, "t" if not r.startswith("(") and not r.startswith(" ") else "tm", 11.5 if not r.startswith("(") else 11)
    d.box(215, 200, 160, 56, "Người dùng cuối", "ac", "Desktop Virtualization User")
    d.line([(295, 196), (295, 168)], "ac", label="role trên app group", at=(300, 186), anchor="start")
    d.box(390, 200, 160, 56, "Phiên người dùng", "plain", "User Session Operator\n(ngắt, đăng xuất, nhắn tin)")
    d.box(565, 200, 160, 56, "Service principal AVD", "warn", "Power On Contributor\nPower On Off Contributor")
    d.line([(645, 196), (645, 180)], "warn", label="gán ở sub/RG chứa VM", at=(638, 191), anchor="end")
    d.text(40, 232, "Hỏi \"least privilege\":", "t", 12, "start", "600")
    d.text(40, 248, "chọn đúng đối tượng", "tm", 12, "start")
    d.text(40, 264, "rồi mới chọn mức quyền", "tm", 12, "start")
    d.text(40, 294, "Owner/Contributor trên storage account không cho quyền SMB · cần Storage File Data SMB Share Contributor", "tm", 11.5, "start")
    return d


# ---------------------------------------------------------------- 08 storage / FSLogix
@diagram
def fslogix_paths():
    d = D("fslogix-paths", 760, 326, "Profile container gắn một file VHDX từ một SMB share qua VHDLocations; Cloud Cache đọc từ cache cục bộ và ghi đồng thời lên nhiều share qua CCDLocations")
    d.text(20, 22, "Profile Container · VHDLocations", "t", 13, "start", "600")
    d.box(20, 40, 160, 70, "Đăng nhập", "plain", "user1")
    d.box(240, 40, 200, 70, "Session host", "plain", "mount profile_user1.vhdx\nthành C:\\Users\\user1")
    d.box(520, 40, 220, 70, "SMB share", "ac", "\\\\storage1.file.core…\\profiles")
    d.line([(180, 75), (236, 75)])
    d.line([(440, 75), (516, 75)], "ac", start=True, label="đọc + ghi", at=(478, 67))
    d.text(20, 160, "Cloud Cache · CCDLocations (không đặt chung VHDLocations)", "t", 13, "start", "600")
    d.rect(20, 176, 160, 114, "plain")
    d.text(100, 198, "Session host", "t", 13, weight="600")
    d.box(36, 220, 128, 50, "Local cache", "ac", "đọc từ đây", size=12.5)
    d.box(520, 176, 220, 50, "Share region 1", "ok", "Azure Files / ANF")
    d.box(520, 240, 220, 50, "Share region 2", "ok", "Azure Files / ANF")
    d.line([(180, 230), (330, 230), (330, 201), (516, 201)], "ok", label="ghi đồng thời", at=(420, 195))
    d.line([(330, 230), (330, 265), (516, 265)], "ok")
    d.text(20, 316, "Mất một region vẫn còn bản ở region kia. GRS thì khác: sao chép bất đồng bộ và phải failover thủ công.", "tm", 11.5, "start")
    return d


@diagram
def share_perms():
    d = D("share-perms", 760, 170, "Người dùng cần qua hai lớp quyền: share-level bằng Azure RBAC và NTFS trên thư mục; thiếu một lớp là không mở được profile")
    d.box(20, 50, 130, 70, "Người dùng", "plain", "đã xác thực SMB\n(AD DS, Entra DS,\nEntra Kerberos)")
    d.box(200, 40, 230, 90, "1 · Share-level (Azure RBAC)", "ac", "Storage File Data SMB\nShare Contributor\n(Reader chỉ đọc: không đủ)")
    d.box(480, 40, 160, 90, "2 · NTFS ACL", "ac", "Users: Modify\n(this folder only)\nCREATOR OWNER: Modify\n(subfolders and files)")
    d.box(690, 50, 50, 70, "VHDX", "ok", None, size=12)
    d.line([(150, 85), (196, 85)])
    d.line([(430, 85), (476, 85)])
    d.line([(640, 85), (686, 85)], "ok")
    d.text(380, 160, "Sửa NTFS lần đầu: mount share bằng storage account key", "tm", 11.5)
    return d


# ---------------------------------------------------------------- 09 images
@diagram
def image_pipeline():
    d = D("image-pipeline", 760, 290, "Quy trình image: tạo VM, cài phần mềm, Sysprep generalize, capture vào Azure Compute Gallery theo thứ tự gallery, definition, version, replicate tới region của host pool")
    steps = [("VM nguồn", "Marketplace\nWin 11 multi-session"), ("Cài đặt", "FSLogix, M365, Teams,\nlanguage pack"),
             ("Sysprep", "/generalize /oobe\n/shutdown /mode:vm"), ("Capture", "chọn Generalized")]
    for i, (t, s) in enumerate(steps):
        x = 20 + i * 185
        d.box(x, 20, 160, 70, t, "ac" if t == "Sysprep" else "plain", s)
        if i:
            d.line([(x - 25, 55), (x - 4, 55)])
    d.frame(20, 120, 720, 150, "Azure Compute Gallery")
    d.text(728, 138, "gallery → image definition → image version", "tm", 11.5, "end")
    d.box(40, 160, 190, 80, "Image definition", "", "Gen2 · Trusted launch\nGeneralized · Win 11")
    d.box(270, 160, 150, 80, "Image version", "", "1.0.0 → 1.1.0\n(\"latest\" = cao nhất)")
    d.box(470, 150, 120, 44, "Replica East US", "ok", None, size=12)
    d.box(470, 206, 120, 44, "Replica West EU", "ok", None, size=12)
    d.box(620, 170, 105, 60, "Host pool", "plain", "West EU", size=12.5)
    d.line([(650, 90), (650, 105), (200, 105), (200, 156)])
    d.line([(230, 200), (266, 200)])
    d.line([(420, 200), (445, 200), (445, 172), (466, 172)], "ok")
    d.line([(445, 200), (445, 228), (466, 228)], "ok", label="replication", at=(446, 258))
    d.line([(590, 228), (605, 228), (605, 200), (616, 200)], "ac")
    return d


# ---------------------------------------------------------------- 10 apps
@diagram
def app_attach():
    d = D("app-attach", 760, 220, "App attach: đóng gói MSIX có ký, giải nén vào VHDX/CIM, đặt trên SMB share, rồi mount vào phiên khi người dùng đăng nhập thay vì cài vào image")
    steps = [("MSI / EXE", "bộ cài gốc", "plain"), ("MSIX", "MSIX Packaging Tool\n+ chứng chỉ ký", ""), ("VHDX / CIM", "msixmgr.exe\ngiải nén", ""),
             ("SMB share", "Azure Files, ANF\n(không dùng Blob)", "ac"), ("Phiên người dùng", "mount khi đăng nhập\nkhông cài vào OS", "ok")]
    for i, (t, s, k) in enumerate(steps):
        x = 20 + i * 148
        d.box(x, 30, 130, 76, t, k, s, size=12.5)
        if i:
            d.line([(x - 18, 68), (x - 4, 68)])
    d.text(20, 140, "Điều kiện để người dùng thấy app:", "t", 12.5, "start", "600")
    d.text(20, 160, "• Session host tin chứng chỉ ký · OS Windows 10/11 Enterprise hoặc multi-session (không có Pro)", "t", 12, "start")
    d.text(20, 178, "• Package được thêm vào host pool và gán cho user · user cũng phải được gán desktop/app group", "t", 12, "start")
    d.text(20, 196, "• Host Entra joined chỉ dùng được với app attach mới (MSIX app attach cũ cần AD DS/Entra DS)", "tm", 12, "start")
    return d


@diagram
def teams_offload():
    d = D("teams-offload", 760, 260, "Teams trên AVD: không có WebRTC Redirector thì âm thanh, video đi vòng qua session host; có redirector thì media đi thẳng từ client tới Teams, host chỉ xử lý giao diện")
    d.text(20, 22, "Không tối ưu: media đi vòng qua host", "tbad", 13, "start", "600")
    d.box(20, 36, 130, 50, "Client", "plain")
    d.box(310, 36, 150, 50, "Session host", "plain", "encode/decode video")
    d.box(610, 36, 130, 50, "Teams", "plain")
    d.line([(150, 61), (306, 61)], "bad", start=True, label="RDP (cả audio/video)", at=(228, 55))
    d.line([(460, 61), (606, 61)], "bad", start=True, label="media", at=(533, 55))
    d.text(20, 134, "Tối ưu: media offload về client", "tok", 13, "start", "600")
    d.box(20, 148, 130, 50, "Client", "plain", "Windows App")
    d.box(310, 148, 150, 50, "Session host", "plain", "Teams VDI + Redirector")
    d.box(610, 148, 130, 50, "Teams", "plain")
    d.line([(150, 166), (306, 166)], "", start=True, label="RDP: chỉ giao diện", at=(228, 160))
    d.line([(460, 166), (606, 166)], "", start=True, label="chat, tín hiệu", at=(533, 160))
    d.line([(85, 198), (85, 222), (675, 222), (675, 202)], "ok", start=True, width=2.5, label="audio/video đi thẳng (WebRTC)", at=(380, 216))
    d.text(380, 250, "Host cần: IsWVDEnvironment = 1 · Remote Desktop WebRTC Redirector Service · Visual C++ Redistributable", "tm", 11.5)
    return d


# ---------------------------------------------------------------- 11 security / UX
@diagram
def where_settings():
    d = D("where-settings", 760, 270, "RDP Properties trên host pool điều khiển kết nối (chuyển hướng thiết bị, hiển thị); giới hạn thời gian phiên, chống chụp màn hình, watermark và chặn ứng dụng phải cấu hình trên session host bằng GPO hoặc Intune")
    d.box(20, 90, 130, 60, "Client", "plain", "Windows App")
    d.box(600, 70, 140, 100, "Session host", "plain", "Windows 10/11\nmulti-session")
    d.line([(150, 120), (596, 120)], "", start=True, label="kết nối RDP", at=(200, 114))
    d.box(230, 20, 300, 64, "RDP Properties (trên host pool)", "ac", "clipboard, ổ đĩa, máy in, audio, camera\nđa màn hình, scale, targetisaadjoined")
    d.line([(380, 84), (380, 112)], "ac")
    d.box(230, 168, 300, 84, "GPO / Intune (trên session host)", "warn", "Session Time Limits (idle, disconnected)\nScreen capture protection · Watermark\nAppLocker / WDAC · Defender")
    d.line([(530, 210), (675, 210), (675, 174)], "warn")
    d.text(20, 190, "RDP Properties", "t", 12, "start", "600")
    d.text(20, 206, "không làm được:", "t", 12, "start", "600")
    d.text(20, 224, "idle timeout, giới hạn", "tbad", 12, "start")
    d.text(20, 240, "thời lượng, chặn app", "tbad", 12, "start")
    return d


# ---------------------------------------------------------------- 12 monitor / BCDR
@diagram
def monitor_flow():
    d = D("monitor-flow", 760, 250, "Dữ liệu giám sát: session host gửi hiệu năng và event qua Azure Monitor Agent, host pool, app group, workspace gửi log qua diagnostic settings; tất cả vào Log Analytics để dùng AVD Insights, KQL và alert")
    d.box(20, 30, 200, 70, "Session host", "plain", "Azure Monitor Agent\nperf counter, event log")
    d.box(20, 140, 200, 80, "Host pool, app group,\nworkspace", "plain", "Diagnostic settings")
    d.box(300, 70, 170, 110, "Log Analytics workspace", "ac", "WVDConnections\nWVDErrors · Perf\nEvent")
    d.line([(220, 65), (260, 65), (260, 110), (296, 110)], "", label="DCR", at=(240, 58))
    d.line([(220, 180), (260, 180), (260, 140), (296, 140)])
    for i, (t, s) in enumerate([("AVD Insights", "workbook"), ("KQL", "summarize dcount(...)"), ("Alerts", "action group")]):
        y = 30 + i * 70
        d.box(560, y, 180, 54, t, "ok" if i == 0 else "plain", s, size=12.5)
        d.line([(470, 125), (515, 125), (515, y + 27), (556, y + 27)], "ok" if i == 0 else "")
    d.text(20, 244, "Activity log chỉ có thao tác control plane, không có ClientOS/ClientVersion của người dùng.", "tm", 11.5, "start")
    return d


@diagram
def dr_active_passive():
    d = D("dr-active-passive", 760, 330, "DR active-passive: mỗi region một host pool; profile ghi đồng thời bằng Cloud Cache, image replicate qua gallery; khi region chính hỏng thì người dùng chuyển sang host pool dự phòng")
    d.box(290, 14, 180, 44, "Người dùng · workspace", "plain", None, size=12.5)
    d.frame(20, 100, 330, 200, "Region chính (active)", "ok")
    d.frame(410, 100, 330, 200, None, "warn")
    d.text(728, 118, "Region DR (passive)", "twarn", 12, "end", "600")
    d.box(190, 126, 140, 60, "Host pool A", "ok", "đang chạy")
    d.box(430, 126, 140, 60, "Host pool B", "warn", "tắt hoặc ít host,\nbật khi failover", size=12.5)
    d.box(40, 126, 130, 60, "Profile share 1", "", None, size=12.5)
    d.box(590, 126, 130, 60, "Profile share 2", "", None, size=12.5)
    d.box(190, 222, 140, 56, "Gallery replica", "", None, size=12.5)
    d.box(430, 222, 140, 56, "Gallery replica", "", None, size=12.5)
    d.box(40, 222, 130, 56, "DC / DNS", "", None, size=12.5)
    d.box(590, 222, 130, 56, "DC / DNS", "", None, size=12.5)
    d.line([(350, 58), (350, 78), (260, 78), (260, 122)], "ok", label="bình thường", at=(300, 72))
    d.line([(410, 58), (410, 78), (500, 78), (500, 122)], "warn", dash=True, label="failover thủ công", at=(460, 72))
    d.line([(190, 150), (174, 150)], "ok")
    d.line([(260, 186), (260, 202), (655, 202), (655, 190)], "ok", label="Cloud Cache ghi cả hai share", at=(470, 196))
    d.line([(330, 250), (426, 250)], "", label="replicate", at=(378, 244))
    d.text(20, 322, "Một host pool không chứa host ở hai region · DC/DNS và kết nối on-prem cũng phải có ở region DR.", "tm", 11.5, "start")
    return d


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for fn in ALL:
        d = fn()
        (OUT / f"{d.name}.svg").write_text(d.svg(), encoding="utf-8")
    print(len(ALL), "diagrams")


if __name__ == "__main__":
    main()
