"""Lab "Danh tính & join domain": data for the #/idlab page.

Four parts, all rendered by viewIdLab() in js/app.js:
  CONCEPTS  the three directory services (AD DS on-prem, Microsoft Entra ID, Entra Domain Services)
            as cards plus a comparison table (ROWS) and the "three hybrids" box (HYBRIDS).
  SCEN      exam situations as single-choice questions. The FIRST option is the right one;
            the page shuffles options. qids = exam questions that test the same idea.
  CA        Conditional Access builder: pick one value per slot. Each slot lists accepted values.
The sign-in simulator's rules live in js/app.js (idSim) because they are logic, not data;
its presets are here (PRESETS) so they can name the exam questions they reproduce.
Text follows the current answer key of this site (see knowledge/06-identity.md).
"""

CONCEPTS = [
    {
        "id": "adds",
        "name": "AD DS (Active Directory on-premises)",
        "short": "AD DS",
        "icon": "🏢",
        "one": "Active Directory truyền thống: một domain như contoso.com chạy trên các domain controller (DC) Windows Server mà công ty tự dựng và tự quản lý.",
        "analogy": "Giống tòa nhà công ty có phòng bảo vệ riêng: công ty tự thuê bảo vệ (DC), tự làm thẻ cho nhân viên, tự đặt nội quy (GPO).",
        "points": [
            "DC đặt ở văn phòng hoặc trên Azure VM. Bạn lo cài đặt, vá lỗi, sao lưu, và có quyền **Domain Admins**.",
            "Nói chuyện bằng **Kerberos, NTLM, LDAP** và áp **Group Policy (GPO)** theo **OU**.",
            "Máy tính **domain join** vào được. Session host join AD DS thì phải \"nhìn thấy\" DC: VPN/ExpressRoute về văn phòng hoặc DC trên Azure, và **DNS của VNet trỏ về DC** (Q14, Q277).",
            "AVD vẫn bắt đăng nhập Entra ID trước, nên user phải được **đồng bộ** lên Entra ID bằng Entra Connect hoặc Cloud Sync (user hybrid).",
        ],
        "keys": ["on-premises Active Directory domain", "joined to contoso.com", "domain controllers", "Active Directory Domain Services (AD DS)", "Group Policy Object (GPO)"],
    },
    {
        "id": "entra",
        "name": "Microsoft Entra ID (tên cũ Azure AD)",
        "short": "Entra ID",
        "icon": "☁️",
        "one": "Dịch vụ danh tính trên cloud của Microsoft: tenant như contoso.onmicrosoft.com, nơi người dùng đăng nhập vào Azure, Microsoft 365 và AVD.",
        "analogy": "Giống cổng soát vé điện tử trên Internet: kiểm tra bạn là ai rồi phát vé (token) để vào các ứng dụng cloud. Không có phòng bảo vệ, không có nội quy GPO.",
        "points": [
            "Microsoft vận hành toàn bộ, không có DC để bạn quản lý, **không có OU, không có GPO**. Thiết lập cho máy thì dùng **Intune**.",
            "Nói chuyện bằng giao thức web: **OAuth 2.0, OpenID Connect, SAML**. Không phải Kerberos/LDAP truyền thống.",
            "Người dùng có ba nguồn: **cloud-only** (tạo thẳng trong Entra), **synced/hybrid** (tạo trong AD DS rồi đồng bộ lên), **guest** (B2B, tenant khác).",
            "Máy tính **Microsoft Entra join** vào được, nhưng đó không phải domain join. **AVD luôn cần Entra ID** dù host join kiểu gì: đăng nhập feed, gán app group, MFA, Conditional Access.",
        ],
        "keys": ["Microsoft Entra tenant", "Azure Active Directory (Azure AD) tenant", "cloud-only", "Microsoft Entra joined", "Conditional Access"],
    },
    {
        "id": "entrads",
        "name": "Microsoft Entra Domain Services (tên cũ Azure AD DS)",
        "short": "Entra DS",
        "icon": "🧰",
        "one": "Domain \"cho thuê\": Microsoft dựng sẵn một managed domain (ví dụ aaddscontoso.com) gồm 2 DC trong VNet bạn chọn, người dùng lấy từ Entra ID.",
        "analogy": "Giống thuê dịch vụ bảo vệ trọn gói: có phòng bảo vệ và nội quy như tòa nhà truyền thống, nhưng bên cho thuê vận hành, bạn không vào được phòng máy.",
        "points": [
            "Có **Kerberos, NTLM, LDAP, GPO** như AD DS, nên máy **domain join** được và ứng dụng cũ chạy được. Nhưng bạn **không có Domain Admins** và không đăng nhập DC.",
            "Người được join máy và sửa GPO là nhóm **AAD DC Administrators** (Q40). Có sẵn hai GPO **AADDC Users** và **AADDC Computers**, sửa bằng RSAT từ một máy đã join (Q68, Q69).",
            "User đồng bộ **một chiều** từ Entra ID xuống, cả cloud-only lẫn hybrid. Cần **password hash**: user cloud-only có từ trước phải **đổi mật khẩu** một lần (Q40).",
            "Tạo xong phải **sửa DNS của VNet** trỏ về 2 IP của DC (Q2). Đây là **một domain khác** với domain on-prem: GPO ở đây không áp cho máy join AD on-prem (Q147, Q321).",
        ],
        "keys": ["Azure AD DS managed domain", "Microsoft Entra Domain Services", "AADDC Users / AADDC Computers", "AAD DC Administrators"],
    },
]

# comparison table: (criterion, AD DS, Entra ID, Entra DS)
ROWS = [
    ("Ai vận hành DC?", "Bạn (văn phòng hoặc Azure VM)", "Không có DC. Microsoft vận hành dịch vụ", "Microsoft (2 DC trong VNet của bạn)"),
    ("Giao thức", "Kerberos, NTLM, LDAP", "OAuth 2.0, OpenID Connect, SAML", "Kerberos, NTLM, LDAP"),
    ("Máy join vào được?", "Có: domain join", "Có: Microsoft Entra join (không phải domain)", "Có: domain join"),
    ("Group Policy, OU", "Có, toàn quyền", "Không. Dùng Intune", "Có: AADDC Users, AADDC Computers, OU tự tạo"),
    ("Quyền quản trị cao nhất", "Domain Admins", "Global Administrator (role Entra)", "AAD DC Administrators (không có Domain Admins)"),
    ("User đến từ đâu", "Tạo trong AD (Users and Computers)", "Cloud-only, đồng bộ từ AD DS, hoặc guest", "Đồng bộ một chiều từ Entra ID"),
    ("Đồng bộ", "AD DS → Entra ID bằng Entra Connect / Cloud Sync", "Nhận từ AD DS, đẩy xuống Entra DS", "Chỉ nhận từ Entra ID, không đẩy ngược"),
    ("Vai trò trong AVD", "Nơi session host join (cách cổ điển)", "Luôn cần: đăng nhập feed, app group, MFA, CA", "Nơi session host join khi không có AD on-prem"),
    ("FSLogix trên Azure Files", "Bật AD DS authentication (join storage vào domain)", "Bật Microsoft Entra Kerberos (host Entra joined)", "Bật identity source Entra Domain Services"),
]

HYBRIDS = [
    ("Hybrid identity (user hybrid / synced user)",
     "Tài khoản tạo trong AD DS rồi đồng bộ lên Entra ID. Có mặt ở cả hai nơi, có SID của AD. Đây là loại duy nhất đăng nhập được host join AD DS (Q103) và dùng được FSLogix trên host Entra joined theo đáp án đề (Q113, Q174)."),
    ("Microsoft Entra hybrid joined (thiết bị)",
     "Máy join AD DS on-prem và đồng thời được đăng ký vào Entra ID. Vẫn nhận GPO của domain on-prem, cộng thêm Intune auto-enroll. Đề hỏi \"quản lý host join AD bằng Intune/Endpoint Manager\" thì chọn cấu hình hybrid joined (Q151, Q208)."),
    ("Hybrid tenant",
     "Tenant Entra ID có nhận user đồng bộ từ AD DS on-prem. Chỉ là bối cảnh, chưa nói gì về kiểu join của session host. Đọc tiếp đề để xem host join vào đâu (Q90, Q111)."),
]

# sign-in simulator presets: settings + the exam question they reproduce
PRESETS = [
    {"label": "Q103: User cloud-only, host join AD DS", "q": [103, 111],
     "s": {"join": "adds", "user": "cloud", "client": "winjoined", "rdp": "none", "role": True, "ag": True, "store": "none"}},
    {"label": "Q111: Guest, host Entra joined", "q": [111],
     "s": {"join": "entra", "user": "guest", "client": "winother", "rdp": "sso", "role": True, "ag": True, "store": "none"}},
    {"label": "Q40: User cloud-only cũ, host Entra DS", "q": [40],
     "s": {"join": "entrads", "user": "cloudold", "client": "winjoined", "rdp": "none", "role": True, "ag": True, "store": "files-entrads"}},
    {"label": "Q268: Thiếu role VM User Login", "q": [268],
     "s": {"join": "entra", "user": "cloud", "client": "winjoined", "rdp": "none", "role": False, "ag": True, "store": "none"}},
    {"label": "Q289: Máy Linux/macOS, host Entra joined", "q": [289, 261, 300],
     "s": {"join": "entra", "user": "synced", "client": "mac", "rdp": "none", "role": True, "ag": True, "store": "none"}},
    {"label": "Q170: Cloud-only + Azure NetApp Files", "q": [170],
     "s": {"join": "entra", "user": "cloud", "client": "winjoined", "rdp": "sso", "role": True, "ag": True, "store": "anf"}},
    {"label": "Q187: Host Entra DS, storage join AD DS", "q": [187],
     "s": {"join": "entrads", "user": "synced", "client": "winjoined", "rdp": "none", "role": True, "ag": True, "store": "files-adds"}},
    {"label": "Q208: Host join AD, muốn quản lý bằng Intune", "q": [208, 151],
     "s": {"join": "hybrid", "user": "synced", "client": "winjoined", "rdp": "none", "role": True, "ag": True, "store": "files-adds"}},
    {"label": "Q113: User chỉ có trong AD, chưa sync", "q": [113],
     "s": {"join": "entra", "user": "adonly", "client": "winjoined", "rdp": "none", "role": True, "ag": True, "store": "files-kerb"}},
]

SCEN = []


def S(sid, group, q, options, why, qids):
    SCEN.append({"id": sid, "group": group, "q": q, "opts": options, "why": why, "qids": qids})


G1, G2, G3, G4, G5 = ("Chọn đúng dịch vụ danh tính", "Ai đăng nhập được?", "Cấu hình ở đâu: GPO hay Intune?",
                      "Lưu FSLogix theo kiểu join", "Conditional Access và MFA")

S("pick-entrads", G1,
  "Công ty không có AD on-prem, chỉ có Entra ID với user cloud-only. Họ cần session host domain-joined để dùng Group Policy và một ứng dụng cũ xác thực bằng Kerberos/LDAP, nhưng không muốn tự quản lý domain controller.",
  ["Microsoft Entra Domain Services", "Dựng AD DS trên Azure VM", "Microsoft Entra join cho session host", "Microsoft Entra hybrid join"],
  "Cần GPO + Kerberos/LDAP mà không tự vận hành DC: đó đúng là Entra DS (managed domain). AD DS trên VM cũng làm được nhưng phải tự quản lý DC. Entra join không có GPO/LDAP. Hybrid join cần AD DS on-prem.",
  [269, 192])
S("pick-entra", G1,
  "Công ty mới, mọi user là cloud-only, quản lý máy bằng Intune, muốn ít hạ tầng nhất. Session host nên join vào đâu?",
  ["Microsoft Entra ID (Entra joined)", "Microsoft Entra Domain Services", "AD DS trên Azure VM", "Workgroup, không join"],
  "Không cần GPO, không cần domain: Entra joined là đơn giản nhất. Nhớ gán role Virtual Machine User Login cho user (Q268).",
  [268, 111])
S("hybrid-need", G1,
  "Session host join domain contoso.com (AD on-prem). Tài khoản người dùng phải tồn tại ở đâu để dùng AVD?",
  ["Cả AD DS và Entra ID (user hybrid, đồng bộ bằng Entra Connect)", "Chỉ trong Entra ID", "Chỉ trong AD DS", "Trong Entra Domain Services"],
  "Đăng nhập hai lần: lần một vào Entra ID để lấy feed, lần hai vào Windows trên host (cần tài khoản AD). Vì vậy phải là user hybrid.",
  [103, 111])
S("entrads-dns", G1,
  "Bạn vừa tạo managed domain Entra Domain Services litwareinc.com trong VNET1. Muốn tạo session host join domain này. Việc đầu tiên?",
  ["Sửa DNS servers của VNET1 trỏ về IP của 2 DC managed domain", "Sửa DNS zone litwareinc.com", "Thêm custom domain vào tenant", "Cài Entra Connect cloud sync"],
  "VM phải tìm được DC qua DNS. Entra DS chính là DNS server của managed domain, nên VNet phải trỏ DNS về 2 IP đó.",
  [2])
S("entrads-admin", G1,
  "Admin1 sẽ dùng để join session host vào managed domain Entra Domain Services. Làm gì trước?",
  ["Thêm Admin1 vào nhóm AAD DC Administrators", "Gán role Cloud device administrator", "Gán license Microsoft 365 E3", "Gán role Domain Admins cho Admin1"],
  "Entra DS không có Domain Admins. Nhóm có quyền join máy và quản trị managed domain là AAD DC Administrators.",
  [40, 74])
S("entrads-pwd", G1,
  "Host join Entra Domain Services. User cloud-only tạo từ trước khi bật dịch vụ không đăng nhập được Windows. Nguyên nhân?",
  ["Chưa có password hash trong managed domain: user phải đổi mật khẩu", "Thiếu role Virtual Machine User Login", "User phải là guest", "Thiếu custom RDP property targetisaadjoined"],
  "Entra DS cần NTLM/Kerberos hash. Hash chỉ sinh ra khi user đổi mật khẩu sau khi bật Entra DS. Role VM User Login chỉ dành cho host Entra joined.",
  [40])
S("multi-region", G1,
  "Host join AD on-prem litware.com, đặt ở nhiều region Azure. Đăng nhập chậm vì DC ở xa. Chọn hai việc?",
  ["Đặt DC ghi được của litware.com trên Azure VM ở mỗi region và tạo AD site cho mỗi region",
   "Đặt RODC ở mỗi region", "Tạo một managed domain Entra DS ở mỗi region", "Chuyển mọi host sang Entra joined"],
  "Host tìm DC gần nhất theo AD site. RODC không ghi được (domain join cần ghi). Entra DS là domain khác, không phải litware.com.",
  [321, 333])
S("vnet-dns-adds", G1,
  "VNet mới nối VPN về văn phòng. Session host sẽ join AD on-prem contoso.com. Cấu hình gì đầu tiên, ít công nhất?",
  ["DNS servers của VNet trỏ về DNS/DC của AD", "DNS trên từng VM", "Azure DNS mặc định cho VNet", "RDP properties của host pool"],
  "Muốn domain join phải phân giải được tên domain, nên DNS phải là DNS của AD. Đặt ở cấp VNet thì mọi VM tự nhận.",
  [277, 14])

S("who-adds", G2,
  "Host join AD DS. User1 đồng bộ từ AD, User2 cloud-only, User3 guest từ tenant đối tác. Cả ba được gán app group. Ai đăng nhập được Windows?",
  ["Chỉ User1", "User1 và User2", "User1 và User3", "Cả ba"],
  "Host AD DS chỉ biết tài khoản có trong AD. Cloud-only và guest không có tài khoản AD.",
  [103, 111])
S("who-entra", G2,
  "Cùng ba user như trên nhưng host Microsoft Entra joined (đã bật SSO và gán role VM User Login). Ai đăng nhập được?",
  ["Cả ba: hybrid, cloud-only và guest", "Chỉ User1", "User1 và User2", "Chỉ User2"],
  "Host Entra joined nhận mọi danh tính trong tenant. Guest (external identity) được hỗ trợ khi bật SSO. Đáp án Q111 cũng chọn cả guest.",
  [111])
S("who-role", G2,
  "Host Entra joined. User báo \"your account is not configured to sign in\". Gán role nào, ít quyền nhất?",
  ["Virtual Machine User Login", "Virtual Machine Administrator Login", "Desktop Virtualization User", "Virtual Machine Contributor"],
  "Đăng nhập Windows trên VM Entra joined cần role VM User Login. Desktop Virtualization User chỉ cho thấy app group, chưa cho vào Windows.",
  [268])
S("who-linux", G2,
  "50 user dùng máy Linux kết nối tới host Entra joined. Custom RDP property nào?",
  ["targetisaadjoined:i:1", "enablecredsspsupport:i:0", "authentication level:i:2", "redirectclipboard:i:0"],
  "Thiết bị không join cùng tenant (Linux, macOS, Android, web, Windows cá nhân) cần targetisaadjoined:i:1 để đăng nhập bằng username/password. Hoặc bật SSO với enablerdsaadauth:i:1.",
  [289, 261, 300])
S("who-sso", G2,
  "Bật SSO bằng Microsoft Entra authentication cho RDP. Phải sửa remoteDesktopSecurityConfiguration trên service principal nào?",
  ["Windows Cloud Login", "Azure Virtual Desktop", "Windows 365", "Microsoft Azure Windows Virtual Machine Sign-in"],
  "Windows Cloud Login (và Microsoft Remote Desktop) là app xác thực vào session host khi có SSO. App Azure Virtual Desktop dùng cho feed.",
  [173, 84])

S("gpo-edge", G3,
  "Desktop cá nhân hybrid joined vào domain on-prem và đã enroll Intune. Tenant còn có một managed domain Entra DS. Cách nào cấu hình được bảo mật Edge?",
  ["GPO trong domain on-prem, hoặc configuration profile Intune", "GPO trong managed domain Entra DS", "Compliance policy trong Intune", "Conditional Access"],
  "Máy join domain on-prem nên nhận GPO của domain đó, và đã enroll Intune nên nhận configuration profile. GPO của Entra DS chỉ áp cho máy join Entra DS. Compliance chỉ đánh giá, không cấu hình.",
  [138, 139, 140, 147])
S("gpo-entrads-idle", G3,
  "Host join Entra Domain Services. Muốn đặt idle session timeout. Làm ở đâu?",
  ["Sửa GPO AADDC Users hoặc AADDC Computers từ máy đã join managed domain", "RDP Properties của host pool, mục Session behavior", "RDP Properties, mục Advanced", "Group Policy trên DC của managed domain"],
  "Idle timeout là chính sách Remote Desktop Services trong GPO. RDP Properties không có thiết lập này. Bạn không đăng nhập được DC của Entra DS.",
  [68, 69, 70, 75, 106])
S("gpo-adds-limit", G3,
  "Host join AD on-prem contoso.com. Giới hạn mỗi phiên 3 giờ. Cấu hình gì?",
  ["GPO trong contoso.com link vào OU chứa session host", "Thuộc tính workspace", "RDP Properties của host pool", "Just-in-time VM access"],
  "Session time limits là GPO. Host thuộc domain nào thì sửa GPO ở domain đó.",
  [135])
S("intune-adds", G3,
  "Personal host pool, host join AD on-prem. Muốn dùng Microsoft Endpoint Manager (Intune) quản lý cập nhật bảo mật.",
  ["Cấu hình session host thành Microsoft Entra hybrid joined", "Đổi sang pooled, depth-first", "Dùng image multi-session", "Chuyển host sang Entra DS"],
  "Máy join AD chỉ auto-enroll Intune khi là hybrid joined (join AD + đăng ký Entra).",
  [151, 208])
S("gpo-loopback", G3,
  "GPO chỉ có user settings được link vào OU chứa computer của session host, nhưng không áp cho user khi đăng nhập. Bật gì?",
  ["Loopback processing", "FSLogix profiles", "Roaming profiles bắt buộc", "Restricted groups"],
  "User settings mặc định đi theo OU của user. Loopback cho phép áp user settings theo OU của máy.",
  [127])
S("gpo-localadmin", G3,
  "Personal host pool join AD on-prem. Muốn mỗi user tự vào nhóm Administrators của đúng VM mình đăng nhập.",
  ["Group Policy Preferences trong GPO (Local Users and Groups)", "Role assignment cho host pool", "Role assignment cho từng VM", "Device setting trong Entra ID"],
  "Nhóm local trên máy join AD quản lý bằng GPO. Role Azure chỉ cấp quyền trên tài nguyên Azure.",
  [76])

S("fs-adds", G4,
  "Host join AD DS (domain contoso.com sync lên Entra). Lưu FSLogix trên Azure Files storage1. Làm gì với storage1?",
  ["Join storage1 vào domain AD DS (bật AD DS authentication)", "Bật Microsoft Entra Kerberos", "Bật identity source Entra Domain Services", "Tạo SAS cho người dùng"],
  "Xác thực SMB đi theo nơi host join: host AD DS thì storage phải join cùng domain AD DS.",
  [137, 164])
S("fs-entrads", G4,
  "Host join Entra Domain Services. Lưu FSLogix trên Azure Files và gán quyền share cho tài khoản Entra.",
  ["Bật identity source = Microsoft Entra Domain Services cho storage account", "Join storage vào domain AD on-prem", "Bật Microsoft Entra Kerberos", "Dùng storage key trên session host"],
  "Host join Entra DS nên storage cũng phải \"join\" managed domain Entra DS. Join vào AD on-prem là domain khác.",
  [114, 187, 288])
S("fs-entra", G4,
  "Host Microsoft Entra joined, tenant hybrid. Share mới trên Azure Files cần chứa FSLogix. Bật gì?",
  ["Microsoft Entra Kerberos", "Microsoft Entra Domain Services", "Security profile Maximum security", "AD DS authentication"],
  "Host Entra joined không có domain. Nó lấy Kerberos ticket từ Entra ID để mount SMB.",
  [273, 160, 283])
S("fs-cloud-anf", G4,
  "Mọi user cloud-only, host Entra joined. Chọn storage cho FSLogix.",
  ["Azure Files với Microsoft Entra Kerberos", "Azure NetApp Files", "Azure Blob (block blobs)", "Ổ đĩa gắn vào từng VM"],
  "ANF SMB bắt buộc join AD DS hoặc Entra DS, không có ở đây. Blob không phải SMB.",
  [170])
S("fs-who", G4,
  "Host Entra joined, Azure Files bật Entra Kerberos. User1 chỉ có trong AD (chưa sync), User2 hybrid, User3 cloud-only. Theo đáp án đề, ai dùng được FSLogix?",
  ["Chỉ User2", "User2 và User3", "Cả ba", "Chỉ User1"],
  "Đáp án đề: Entra Kerberos cho Azure Files cần user hybrid (có SID AD để gán NTFS). User1 không có trong Entra. Tài liệu mới có hỗ trợ cloud-only, nhưng đề vẫn chấm theo hybrid.",
  [113, 90, 174])
S("fs-anf", G4,
  "Host join AD on-prem. Lưu profile trên Azure NetApp Files. Bước bắt buộc để volume SMB xác thực được user?",
  ["Tạo Active Directory connection cho NetApp account", "Bật Microsoft Entra Kerberos", "Bật identity source Entra DS cho storage account", "Gán role Reader"],
  "Volume SMB của ANF join domain qua Active Directory connection. Thứ tự: NetApp account, capacity pool/AD connection, SMB volume.",
  [22, 150])

S("ca-location", G5,
  "User chỉ được kết nối AVD từ hai văn phòng Seattle và Vancouver. Dùng gì?",
  ["Conditional Access với named locations", "NSG trên subnet session host", "Azure Firewall", "RDP Shortpath"],
  "Client kết nối tới gateway của Microsoft, không vào thẳng VNet, nên NSG/Firewall không lọc được. CA kiểm tra IP lúc đăng nhập.",
  [108, 142])
S("ca-timeline", G5,
  "Policy: MFA cho Azure Virtual Desktop, sign-in frequency 1 giờ. User subscribe workspace lúc 09:10 (bị hỏi MFA). Lúc 09:20 user mở desktop. Có bị hỏi MFA không?",
  ["Không, vẫn trong 1 giờ", "Có, mỗi lần kết nối đều hỏi", "Có, vì mở desktop là app khác", "Không, MFA chỉ hỏi một lần duy nhất"],
  "Trong khoảng sign-in frequency thì không hỏi lại. Quá 1 giờ (ví dụ 13:50) thì hỏi lại.",
  [72])
S("ca-exo", G5,
  "Policy chỉ chọn target Azure Virtual Desktop, bắt MFA. Trong phiên AVD, user mở Outlook (Exchange Online). Policy này có bắt MFA cho Exchange Online không?",
  ["Không, Exchange Online không nằm trong target resources", "Có, vì đang ở trong phiên AVD", "Có, nếu user ở ngoài văn phòng", "Chỉ khi dùng trình duyệt"],
  "Policy chỉ áp cho ứng dụng nằm trong target resources.",
  [67])
S("ca-secdef", G5,
  "Tenant mới, muốn user xác thực lại mỗi 6 giờ khi dùng AVD. Theo đáp án đề, làm gì trước?",
  ["Tạo Conditional Access policy (sign-in frequency)", "Cấu hình authentication methods policy", "Bật per-user MFA", "Đổi RDP properties"],
  "Sign-in frequency chỉ có trong CA. Thực tế còn phải tắt Security defaults khi bật policy, nhưng đáp án mẫu của Q96 là tạo policy.",
  [96, 168])
S("ca-number", G5,
  "Muốn dùng number matching khi xác thực vào Pool1 (host Entra joined). Cấu hình ở đâu?",
  ["Microsoft Authenticator, trong Authentication methods của Entra admin center", "SMS trong Intune", "RDP Properties của host pool", "Conditional Access session control"],
  "Number matching là tính năng của Authenticator push, cấu hình trong Authentication methods.",
  [100, 97])

# Conditional Access builder. Slot values shown as dropdowns; each scenario lists the accepted values.
CA_SLOTS = [
    ("target", "Target resources (Cloud apps)", ["Azure Virtual Desktop", "Windows Cloud Login (Microsoft Remote Desktop)", "All cloud apps", "Office 365 Exchange Online"]),
    ("cond", "Conditions", ["Không cần điều kiện", "Locations (named locations)", "Client apps: Browser", "Device platforms", "Sign-in risk"]),
    ("grant", "Grant", ["Không cần", "Require MFA", "Require MFA + device compliant", "Require authentication strength", "Block access"]),
    ("session", "Session", ["Không cần", "Sign-in frequency", "Persistent browser session", "Use app enforced restrictions"]),
]
CA = [
    {"id": "ca-mfa", "req": "Group1 phải nhập MFA mỗi khi kết nối tới Azure Virtual Desktop.", "qids": [20, 66],
     "ans": {"target": ["Azure Virtual Desktop"], "cond": ["Không cần điều kiện"], "grant": ["Require MFA"], "session": ["Không cần"]},
     "why": "MFA là Grant control. Target là app Azure Virtual Desktop (client xác thực app này khi tải feed và kết nối)."},
    {"id": "ca-freq", "req": "Group2 phải xác thực lại mỗi 8 giờ khi dùng AVD.", "qids": [20, 168, 24, 95],
     "ans": {"target": ["Azure Virtual Desktop"], "cond": ["Không cần điều kiện"], "grant": ["Không cần", "Require MFA"], "session": ["Sign-in frequency"]},
     "why": "Xác thực lại theo chu kỳ là Session control: Sign-in frequency. Grant có thể để trống hoặc kèm MFA."},
    {"id": "ca-sso", "req": "Bắt MFA khi user xác thực vào session host đã bật single sign-on (SSO).", "qids": [84],
     "ans": {"target": ["Windows Cloud Login (Microsoft Remote Desktop)"], "cond": ["Không cần điều kiện"], "grant": ["Require MFA"], "session": ["Không cần"]},
     "why": "Khi có SSO, bước đăng nhập vào host dùng app Windows Cloud Login (tên cũ Microsoft Remote Desktop). Tải feed thì dùng app Azure Virtual Desktop."},
    {"id": "ca-browser", "req": "Chỉ khi user dùng trình duyệt web (web client) mới bắt dùng Authenticator (MFA).", "qids": [101],
     "ans": {"target": ["Azure Virtual Desktop"], "cond": ["Client apps: Browser"], "grant": ["Require MFA"], "session": ["Không cần"]},
     "why": "Client apps phân biệt Browser với app desktop/mobile. Device platforms chỉ phân biệt hệ điều hành."},
    {"id": "ca-compliant", "req": "Thiết bị enroll Intune. Bắt MFA và thiết bị phải compliant.", "qids": [110],
     "ans": {"target": ["Azure Virtual Desktop"], "cond": ["Không cần điều kiện"], "grant": ["Require MFA + device compliant"], "session": ["Không cần"]},
     "why": "Cả hai đều là Grant control, chọn \"Require all the selected controls\"."},
    {"id": "ca-passwordless", "req": "Khi kết nối AVD, user bắt buộc dùng phương thức passwordless (phishing-resistant).", "qids": [115, 117],
     "ans": {"target": ["Azure Virtual Desktop"], "cond": ["Không cần điều kiện", "Client apps: Browser"], "grant": ["Require authentication strength"], "session": ["Không cần"]},
     "why": "Require MFA không ép được phương thức cụ thể. Authentication strength (Passwordless MFA / Phishing-resistant) thì ép được."},
    {"id": "ca-office", "req": "Chỉ cho kết nối AVD từ IP public của văn phòng, mọi nơi khác bị chặn.", "qids": [108, 142],
     "ans": {"target": ["Azure Virtual Desktop"], "cond": ["Locations (named locations)"], "grant": ["Block access"], "session": ["Không cần"]},
     "why": "Tạo named location cho IP văn phòng. Policy: Locations = Any location, exclude văn phòng → Block access."},
]

IDLAB = {"concepts": CONCEPTS, "rows": ROWS, "hybrids": HYBRIDS, "presets": PRESETS, "scen": SCEN,
         "caSlots": [{"id": i, "label": l, "opts": o} for i, l, o in CA_SLOTS], "ca": CA}

for c in CA:
    for k, v in c["ans"].items():
        opts = dict((i, o) for i, _, o in CA_SLOTS)[k]
        assert all(x in opts for x in v), (c["id"], k, v)
assert len({s["id"] for s in SCEN}) == len(SCEN)


# ------------------------------------------------------------------ exam-style drill ("Luyện kiểu đề")
# Same answer choices, different join type: the point is to learn which detail of the stem
# changes the answer (Q288 vs Q160 vs Q164). English follows the exam wording; vi = short hint.
#   kind "order":  steps [{t, why, after}] + wrong [{t, why}]  (after = indexes that must come first)
#   kind "select": rows [{label, opts, ans: [accepted], why}]
#   kind "yn":     rows [{t, ans: "Yes"|"No", why}]
DRILL = []

JOIN_EN = {
    "adds": "Pool1 contains session hosts that are joined to an Active Directory Domain Services (AD DS) domain named contoso.com. Contoso.com syncs with a Microsoft Entra tenant.",
    "entrads": "Pool1 contains session hosts that are joined to a Microsoft Entra Domain Services managed domain named aadds.contoso.com.",
    "entra": "You have a hybrid Microsoft Entra tenant. Pool1 contains session hosts that are Microsoft Entra joined.",
}
JOIN_VI = {"adds": "host join AD DS", "entrads": "host join Entra Domain Services", "entra": "host Microsoft Entra joined"}
cap = lambda t: t[:1].upper() + t[1:]

A_AUTH = {
    "adds": ("Join storage1 to contoso.com by running Join-AzStorageAccount (AD DS authentication).",
             "Host join AD DS nên storage phải join cùng domain AD DS."),
    "entrads": ("Enable the Microsoft Entra Domain Services identity source for storage1.",
                "Host join managed domain nên storage dùng identity source Entra Domain Services (Q288)."),
    "entra": ("Enable Microsoft Entra Kerberos authentication for storage1.",
              "Host Entra joined không có domain: storage dùng Entra Kerberos, host lấy ticket từ Entra ID (Q160, Q273)."),
}
A_ROLE = ("Assign the Storage File Data SMB Share Contributor role to the users.",
          "Quyền cấp share để user đọc ghi profile của mình.")
A_NTFS = ("Configure NTFS permissions on share1.", "Quyền cấp thư mục (Modify cho user, Full control cho admin).")
A_TICKET = ("Enable Kerberos ticket retrieval (CloudKerberosTicketRetrievalEnabled) on the session hosts.",
            "Chỉ host Entra joined cần: bật để Windows xin được Kerberos ticket từ Entra ID.")
A_REG = ("Configure the FSLogix registry settings (Enabled and VHDLocations) on the session hosts.",
         "Bước cuối: chỉ cho FSLogix đường dẫn share sau khi quyền đã xong.")
A_WRONG = [
    ("Assign the Storage File Data SMB Share Reader role to the users.", "Reader chỉ đọc, profile cần ghi (Q288)."),
    ("Assign the Storage File Data SMB Share Elevated Contributor role to the users.", "Elevated Contributor cho phép sửa quyền NTFS: dành cho admin, quá quyền với user (Q137)."),
    ("Generate a shared access signature (SAS) for storage1.", "FSLogix xác thực bằng danh tính của user, không dùng SAS hay access key (Q164)."),
]
for j in ("adds", "entrads", "entra"):
    others = [(A_AUTH[k][0], f"Đây là cách cho {JOIN_VI[k]}, không khớp với {JOIN_VI[j]}.") for k in A_AUTH if k != j]
    steps = [{"t": A_AUTH[j][0], "why": A_AUTH[j][1], "after": []},
             {"t": A_ROLE[0], "why": A_ROLE[1], "after": [0]},
             {"t": A_NTFS[0], "why": A_NTFS[1], "after": [1]}]
    if j == "entra":
        steps.append({"t": A_TICKET[0], "why": A_TICKET[1], "after": [0]})
    steps.append({"t": A_REG[0], "why": A_REG[1], "after": list(range(1, len(steps)))})
    wrong = [{"t": t, "why": w} for t, w in others + A_WRONG]
    if j != "entra":
        wrong.append({"t": A_TICKET[0], "why": f"Chỉ cần cho host Entra joined. {cap(JOIN_VI[j])} lấy ticket từ domain controller."})
    DRILL.append({
        "id": f"fs-order-{j}", "fam": "FSLogix trên Azure Files: thứ tự cấu hình", "join": j, "kind": "order",
        "stem": ["You have an Azure Virtual Desktop deployment that contains a host pool named Pool1.", JOIN_EN[j],
                 "You have a storage account named storage1 that contains an Azure Files share named share1.",
                 "You need to configure FSLogix profile containers for the users of Pool1 and store the containers on share1.",
                 f"Which {len(steps)} actions should you perform in sequence?"],
        "vi": f"{cap(JOIN_VI[j])}. Cấu hình storage cho FSLogix theo thứ tự. Câu này giống hệt hai câu kia trong nhóm, chỉ khác kiểu join.",
        "steps": steps, "wrong": wrong,
        "why": "Nhớ một khung chung: (1) bật xác thực khớp với nơi host join → (2) role share-level Contributor → (3) NTFS → (4) registry FSLogix. Chỉ bước (1) đổi theo kiểu join, host Entra joined thêm bước bật Kerberos ticket retrieval.",
        "qids": {"adds": [164, 137, 334], "entrads": [288, 114, 187], "entra": [160, 273]}[j]})

# select version (Q137 / Q164 layout): one dropdown for storage1, one for the role
for j in ("adds", "entrads", "entra"):
    DRILL.append({
        "id": f"fs-select-{j}", "fam": "FSLogix trên Azure Files: chọn cấu hình", "join": j, "kind": "select",
        "stem": ["You have an Azure Virtual Desktop host pool named Pool1.", JOIN_EN[j],
                 "You create a storage account named storage1 that contains a file share named share1.",
                 "You need to use FSLogix profile containers in share1 for a group named Group1. The solution must use the principle of least privilege.",
                 "What should you include in the solution?"],
        "vi": f"{cap(JOIN_VI[j])}. Chọn cách xác thực cho storage1 và role cho Group1, ít quyền nhất.",
        "rows": [
            {"label": "For storage1:", "opts": [A_AUTH[k][0] for k in ("adds", "entrads", "entra")] + ["Generate a shared access signature (SAS) for storage1."],
             "ans": [A_AUTH[j][0]], "why": A_AUTH[j][1]},
            {"label": "To Group1, assign the role of:", "opts": ["Storage File Data SMB Share Reader", "Storage File Data SMB Share Contributor",
                                                                  "Storage File Data SMB Share Elevated Contributor", "Storage Blob Data Contributor"],
             "ans": ["Storage File Data SMB Share Contributor"], "why": "Contributor đủ đọc ghi. Reader thiếu quyền ghi, Elevated thừa quyền, Blob không phải SMB."}],
        "why": "Cách xác thực của storage luôn đi theo nơi session host join.",
        "qids": {"adds": [137, 164], "entrads": [187, 114], "entra": [273, 170]}[j]})

# Q103 / Q111 layout: user table, Yes/No per user
USERS_TBL = [["Name", "Type", "Source"],
             ["User1", "Member", "Synced from contoso.com (on-premises AD DS)"],
             ["User2", "Member", "Cloud only (changed password after Entra Domain Services was enabled)"],
             ["User3", "Guest", "Microsoft Entra tenant fabrikam.com"]]
YN = {
    "adds": [("Yes", "User1 có tài khoản trong AD DS nên đăng nhập được."), ("No", "Cloud-only không có tài khoản trong AD DS."), ("No", "Guest không có tài khoản trong AD DS.")],
    "entrads": [("Yes", "User1 đồng bộ AD DS → Entra ID → managed domain."), ("Yes", "Cloud-only đã đổi mật khẩu nên có password hash trong managed domain."),
                ("No", "Guest không có password hash trong managed domain.")],
    "entra": [("Yes", "Host Entra joined nhận user hybrid."), ("Yes", "Host Entra joined nhận user cloud-only."),
              ("Yes", "Guest (external identity) đăng nhập được host Entra joined khi bật SSO (Q111).")],
}
for j in ("adds", "entrads", "entra"):
    DRILL.append({
        "id": f"signin-{j}", "fam": "Ai đăng nhập được session host?", "join": j, "kind": "yn",
        "stem": ["You have a Microsoft Entra tenant named contoso.onmicrosoft.com that contains the users shown in the following table.", {"table": USERS_TBL},
                 "You have an Azure Virtual Desktop host pool named Pool1. " + JOIN_EN[j].replace("Pool1 contains", "Pool1 contains").replace("You have a hybrid Microsoft Entra tenant. ", ""),
                 "All the users are assigned to the application group of Pool1. Pool1 has single sign-on (SSO) enabled and the users have the Virtual Machine User Login role." if j == "entra" else "All the users are assigned to the application group of Pool1.",
                 "For each of the following statements, select Yes if the statement is true. Otherwise, select No."],
        "vi": f"{cap(JOIN_VI[j])}. Xét từng user: nguồn tài khoản có khớp với nơi host join không.",
        "rows": [{"t": f"User{i + 1} can sign in to the session hosts in Pool1.", "ans": a, "why": w} for i, (a, w) in enumerate(YN[j])],
        "why": "Hai câu hỏi luôn đi cùng nhau: host join vào đâu, và tài khoản sinh ra ở đâu.",
        "qids": {"adds": [103, 111], "entrads": [40], "entra": [111, 268]}[j]})

DRILL.append({
    "id": "fslogix-users-entra", "fam": "Ai đăng nhập được session host?", "join": "entra", "chip": "FSLogix + Entra Kerberos", "kind": "yn",
    "stem": ["You have a Microsoft Entra tenant that syncs with an on-premises AD DS domain named corp.contoso.com.",
             {"table": [["Name", "Source"], ["User1", "AD DS only, not synced"], ["User2", "Synced from corp.contoso.com"], ["User3", "Cloud only"]]},
             "You have an Azure Virtual Desktop deployment that contains Microsoft Entra joined session hosts.",
             "You create a storage account named storage1 that has a file share named share1 and Microsoft Entra Kerberos enabled.",
             "You need to implement FSLogix profile containers on share1. For each of the following statements, select Yes if the statement is true. Otherwise, select No."],
    "vi": "Host Entra joined, Azure Files bật Entra Kerberos. Ai dùng được FSLogix theo đáp án đề?",
    "rows": [{"t": "User1 can use an FSLogix profile container on share1.", "ans": "No", "why": "Chưa đồng bộ nên không có trong Entra ID, không đăng nhập AVD được."},
             {"t": "User2 can use an FSLogix profile container on share1.", "ans": "Yes", "why": "User hybrid có SID của AD để gán NTFS."},
             {"t": "User3 can use an FSLogix profile container on share1.", "ans": "No", "why": "Đáp án đề: Entra Kerberos cho Azure Files cần user hybrid. Tài liệu mới có hỗ trợ cloud-only, nhưng đi thi chọn No."}],
    "why": "Q113: đáp án là User2 only.", "qids": [113, 90, 174]})

# Q68-Q75 / Q135 / Q138-Q147 layout: one setting, four pools with different join types
POOLS_TBL = [["Host pool", "Session hosts"],
             ["Pool1", "Joined to the on-premises AD DS domain contoso.com"],
             ["Pool2", "Joined to the Microsoft Entra Domain Services managed domain aadds.contoso.com"],
             ["Pool3", "Microsoft Entra joined and enrolled in Microsoft Intune"],
             ["Pool4", "Microsoft Entra hybrid joined to contoso.com and enrolled in Microsoft Intune"]]
WHERE = ["A Group Policy Object (GPO) in contoso.com", "The AADDC Computers GPO in aadds.contoso.com",
         "A configuration profile in Microsoft Intune", "The RDP Properties of the host pool", "A compliance policy in Microsoft Intune"]
WHERE_ANS = [[WHERE[0]], [WHERE[1]], [WHERE[2]], [WHERE[0], WHERE[2]]]
WHERE_WHY = ["Host join AD on-prem: GPO của chính domain đó (Q135).",
             "Host join managed domain: sửa GPO AADDC Computers (hoặc AADDC Users) từ máy đã join. GPO của contoso.com không áp vào đây (Q147).",
             "Host Entra joined không có GPO: dùng Intune configuration profile.",
             "Hybrid joined nhận cả GPO của contoso.com lẫn Intune configuration profile (Q138, Q139)."]
for sid, chip, what, vi, qids in [
        ("where-idle", "Idle timeout", "configure a time limit for idle Remote Desktop Services sessions", "giới hạn thời gian phiên rảnh (idle timeout)", [68, 69, 70, 75, 135]),
        ("where-edge", "Bảo mật Edge", "configure the security settings of Microsoft Edge", "thiết lập bảo mật Microsoft Edge", [138, 139, 140, 147]),
        ("where-admin", "Local Administrators", "add each user to the local Administrators group of the session host they sign in to", "thêm user vào nhóm Administrators cục bộ", [76])]:
    DRILL.append({
        "id": sid, "fam": "Cấu hình ở đâu: GPO hay Intune?", "join": "mix", "chip": chip, "kind": "select",
        "stem": ["You have an Azure Virtual Desktop deployment that contains the host pools shown in the following table.", {"table": POOLS_TBL},
                 f"You need to {what} for each host pool.", "What should you use for each host pool?"],
        "vi": f"Cùng một việc ({vi}), bốn pool với bốn kiểu join khác nhau. RDP Properties và compliance policy không cấu hình được thiết lập Windows.",
        "rows": [{"label": f"Pool{i + 1}:", "opts": WHERE, "ans": WHERE_ANS[i], "why": WHERE_WHY[i]} for i in range(4)],
        "why": "Thiết lập bên trong Windows đi theo nơi máy được quản lý: domain nào thì GPO domain đó, Entra joined thì Intune.",
        "qids": qids})

DRILL.append({
    "id": "fix-signin", "fam": "Sửa lỗi đăng nhập và join", "join": "mix", "chip": "7 lỗi hay gặp", "kind": "select",
    "stem": ["You have an Azure Virtual Desktop deployment.", "You need to resolve each of the following issues.", "What should you do for each issue?"],
    "vi": "Mỗi dòng là một tình huống trong đề. Nhìn kiểu join trong dòng để chọn.",
    "rows": [
        {"label": "Microsoft Entra joined hosts. Users on Linux and macOS devices cannot sign in:",
         "opts": ["Add the targetisaadjoined:i:1 custom RDP property to the host pool.", "Assign the Virtual Machine User Login role.", "Add the users to AAD DC Administrators.", "Modify the DNS settings of the virtual network."],
         "ans": ["Add the targetisaadjoined:i:1 custom RDP property to the host pool."], "why": "Thiết bị không join cùng tenant cần targetisaadjoined:i:1 (Q289, Q261, Q300)."},
        {"label": "Microsoft Entra joined hosts. Users see \"your account is not configured to sign in\":",
         "opts": ["Add the targetisaadjoined:i:1 custom RDP property to the host pool.", "Assign the Virtual Machine User Login role.", "Assign the Desktop Virtualization User role.", "Change the user passwords."],
         "ans": ["Assign the Virtual Machine User Login role."], "why": "Host Entra joined cần role VM User Login (Q268)."},
        {"label": "New Entra Domain Services managed domain. New session hosts cannot join the domain:",
         "opts": ["Modify the DNS settings of the virtual network.", "Add a custom domain name to the tenant.", "Implement Microsoft Entra Connect cloud sync.", "Assign the Virtual Machine User Login role."],
         "ans": ["Modify the DNS settings of the virtual network."], "why": "VNet phải trỏ DNS về 2 DC của managed domain (Q2)."},
        {"label": "Entra Domain Services. Admin1 cannot join session hosts to the managed domain:",
         "opts": ["Add Admin1 to the AAD DC Administrators group.", "Assign the Cloud device administrator role to Admin1.", "Assign the Domain Admins role to Admin1.", "Assign a Microsoft 365 E3 license to Admin1."],
         "ans": ["Add Admin1 to the AAD DC Administrators group."], "why": "Entra DS không có Domain Admins. Nhóm có quyền là AAD DC Administrators (Q40)."},
        {"label": "Entra Domain Services. An existing cloud-only user cannot sign in to the session hosts:",
         "opts": ["Change the user password.", "Assign the Virtual Machine User Login role.", "Add the user to AAD DC Administrators.", "Sync the user by using Microsoft Entra Connect."],
         "ans": ["Change the user password."], "why": "Đổi mật khẩu để sinh password hash trong managed domain (Q40)."},
        {"label": "Hosts joined to on-premises contoso.com. You must manage security updates by using Microsoft Endpoint Manager:",
         "opts": ["Configure the session hosts as hybrid Azure AD-joined.", "Change the host pool type to Pooled.", "Create Windows 10 Enterprise multi-session images.", "Join the session hosts to Entra Domain Services."],
         "ans": ["Configure the session hosts as hybrid Azure AD-joined."], "why": "Máy join AD on-prem chỉ enroll Intune được khi hybrid joined (Q151, Q208)."},
        {"label": "Hosts joined to on-premises AD in three Azure regions. Sign-in is slow:",
         "opts": ["Deploy writable domain controllers on Azure VMs and create an AD site in each region.", "Deploy read-only domain controllers (RODCs) in each region.", "Create an Entra Domain Services managed domain in each region.", "Join the session hosts to Microsoft Entra ID."],
         "ans": ["Deploy writable domain controllers on Azure VMs and create an AD site in each region."], "why": "DC ghi được + AD site để host tìm DC gần nhất. RODC không join được (Q321, Q333)."}],
    "why": "Mỗi lỗi gắn với một tầng: thiết bị (RDP property), quyền Azure (role), mạng (DNS), domain (AAD DC Administrators, password hash).",
    "qids": [289, 268, 2, 40, 151, 208, 321]})

IDLAB["drill"] = DRILL
for d in DRILL:
    if d["kind"] == "order":
        for i, s in enumerate(d["steps"]):
            assert all(0 <= a < i for a in s["after"]), (d["id"], i)
    if d["kind"] == "select":
        for r in d["rows"]:
            assert all(a in r["opts"] for a in r["ans"]), (d["id"], r["label"])
assert len({d["id"] for d in DRILL}) == len(DRILL)
