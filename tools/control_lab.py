"""Lab "RDP Properties, NSG, Policy hay Conditional Access": data for the #/ctllab page.

Rendered by viewCtlLab() in js/app.js:
  TOOLS    the five controls: where they act, what they can and cannot do.
  PRESETS  settings for the connection simulator (rules live in ctlSim in js/app.js).
  SORT     one-line requirements in exam English; pick the control. `kw` is the deciding
           phrase and must appear verbatim in `en`. Empty `q` = written for this lab.
  DRILL    exam-format questions, same shape as identity_lab.DRILL plus kind "mcq"
           (opts = [text, why] pairs, the FIRST one is right; the page shuffles them).
"""

TOOLS = [
    {"id": "ca", "icon": "🪪", "name": "Conditional Access", "ask": "AI được vào, từ ĐÂU, với điều kiện gì?",
     "where": "Microsoft Entra admin center", "when": "Lúc đăng nhập, trước khi có phiên",
     "can": ["Bắt MFA, passwordless, thiết bị compliant (**Grant**)", "Chỉ cho vào từ văn phòng: named location (**Conditions: Locations**)", "Xác thực lại sau N giờ (**Session: Sign-in frequency**)"],
     "cannot": "Không biết gì về bên trong phiên: không chặn clipboard, web, không ngắt phiên rảnh.",
     "keys": ["MFA", "reauthenticate every", "from only the … offices", "marked as compliant", "passwordless"]},
    {"id": "rdp", "icon": "🔌", "name": "RDP Properties", "ask": "Kết nối giữa máy người dùng và phiên mang theo những gì?",
     "where": "Host pool trong Azure portal", "when": "Lúc client mở kết nối RDP",
     "can": ["Chuyển hướng clipboard, ổ đĩa, máy in, âm thanh", "Hiển thị: độ phân giải, scale factor, nhiều màn hình", "Cách xác thực tới host Entra joined: `targetisaadjoined:i:1`"],
     "cannot": "Không có idle timeout, không giới hạn giờ, không lọc Internet, không chống chụp màn hình.",
     "keys": ["copy and paste", "device redirection", "scale factor", "resolution", "custom RDP property"]},
    {"id": "gpo", "icon": "🪟", "name": "Policy trong Windows (GPO / Intune)", "ask": "Windows trên session host cư xử thế nào?",
     "where": "GPO của domain mà host join, hoặc Intune configuration profile", "when": "Khi phiên đang chạy trên host",
     "can": ["Session Time Limits: idle, tổng thời lượng, đăng xuất khi ngắt kết nối", "Screen capture protection, watermarking", "Edge, AppLocker, nhóm Administrators cục bộ, chặn clipboard **một chiều**"],
     "cannot": "Không quyết định ai được đăng nhập từ đâu. Compliance policy chỉ đánh giá, không cấu hình.",
     "keys": ["idle", "limit user sessions to", "signed out when they disconnect", "screen capture protection", "settings of Microsoft Edge"]},
    {"id": "net", "icon": "🧱", "name": "NSG / Azure Firewall", "ask": "Session host được nói chuyện với địa chỉ nào?",
     "where": "Subnet hoặc NIC của session host (Firewall: trong VNet)", "when": "Mỗi khi gói tin ra hoặc vào VNet",
     "can": ["Chặn phiên ra Internet, vẫn cho service tag bắt buộc của AVD", "Đóng cổng 3389 từ Internet; JIT cũng dựa trên rule của NSG", "Firewall lọc thêm theo tên miền (FQDN)"],
     "cannot": "Không lọc được vị trí người dùng AVD: họ nối tới gateway của Microsoft, không đi thẳng vào VNet.",
     "keys": ["accessing the internet from … sessions", "outbound traffic", "service tag", "port 3389"]},
    {"id": "azp", "icon": "📋", "name": "Azure Policy", "ask": "Tài nguyên Azure được tạo và cấu hình thế nào?",
     "where": "Subscription, management group hoặc resource group", "when": "Khi tạo hoặc sửa tài nguyên Azure",
     "can": ["Chỉ cho cài VM extension đã duyệt", "Chỉ cho tạo VM ở region hoặc cỡ nhất định", "Bắt buộc có tag"],
     "cannot": "Không phải Group Policy: không đặt idle timeout hay Edge, không liên quan tới đăng nhập.",
     "keys": ["only approved virtual machine extensions", "allowed locations", "resources must have a tag"]},
]

# easily confused pairs shown under the cards: (requirement A, tool, requirement B, tool, how to tell)
PAIRS = [
    ("Reauthenticate every eight hours", "ca", "Limit user sessions to eight hours", "gpo",
     "Cùng con số 8 giờ. Chữ **reauthenticate** nói về đăng nhập, còn **limit sessions** nói về phiên Windows (Q168, Q135)."),
    ("Connect from only the Seattle office", "ca", "Prevent sessions from accessing the internet", "net",
     "Người dùng đi **vào** AVD thì qua gateway Microsoft nên dùng CA. Session host đi **ra** thì qua VNet nên dùng NSG (Q108, Q35)."),
    ("Prevent copying between the session and the computer", "rdp", "Prevent copying from the session host to the local device only", "gpo",
     "RDP Properties tắt clipboard cả hai chiều, sửa một chỗ. Muốn chặn **một chiều** thì phải dùng Intune hoặc GPO (Q217, Q102)."),
    ("Disable clipboard redirection", "rdp", "Enable screen capture protection", "gpo",
     "Đều là chống lộ dữ liệu, nhưng screen capture protection không có trong RDP Properties (Q122, Q86)."),
    ("Only approved VM extensions", "azp", "Configure Microsoft Edge security settings", "gpo",
     "Extension là tài nguyên **Azure**, Edge là thiết lập **trong Windows** (Q225, Q139)."),
    ("Devices must be marked as compliant to connect", "ca", "Configure settings on enrolled devices", "gpo",
     "Compliance policy chỉ chấm điểm thiết bị, CA mới chặn. Muốn đặt thiết lập thì dùng configuration profile (Q110, Q140)."),
]

PRESETS = [
    {"label": "Q108: thử bằng NSG", "goal": "Chỉ cho người dùng kết nối từ văn phòng.", "ok": False, "q": [108, 142],
     "note": "Người ở nhà vẫn vào được, dù NSG đã chặn IP nhà. Client nối tới gateway của Microsoft, không gửi gói tin nào thẳng tới subnet.",
     "s": {"loc": "home", "nsg": "inhome"}},
    {"label": "Q108: thử bằng CA", "goal": "Chỉ cho người dùng kết nối từ văn phòng.", "ok": True, "q": [108, 142],
     "note": "Named location chặn ngay ở bước đăng nhập. Đổi vị trí sang văn phòng để thấy vẫn vào được.",
     "s": {"loc": "home", "ca": "loc"}},
    {"label": "Q35: NSG có service tag", "goal": "Phiên không ra được Internet, host vẫn tới dịch vụ Microsoft.", "ok": True, "q": [35, 26],
     "note": "Rule Allow cho service tag đứng trước rule Deny Internet, nên AVD vẫn chạy.",
     "s": {"nsg": "outnet"}},
    {"label": "Chặn Internet nhưng quên service tag", "goal": "Phiên không ra được Internet, host vẫn tới dịch vụ Microsoft.", "ok": False, "q": [35],
     "note": "Host cũng gọi ra dịch vụ AVD qua outbound. Chặn hết thì host mất kết nối, không ai vào được.",
     "s": {"nsg": "outall"}},
    {"label": "Q217: RDP Properties", "goal": "Không copy được giữa phiên và máy người dùng.", "ok": True, "q": [217, 122],
     "note": "Tắt ở host pool là chặn cả hai chiều cho mọi host trong pool.",
     "s": {"rdp": "off"}},
    {"label": "Q102: chặn một chiều", "goal": "Không copy từ phiên ra máy, nhưng vẫn dán vào phiên được.", "ok": True, "q": [102],
     "note": "Chỉ policy trên host mới chọn được chiều. RDP Properties vẫn phải cho phép clipboard.",
     "s": {"pol": "oneway"}},
    {"label": "Q168: 8 giờ của CA", "goal": "Phiên phải bị ngắt sau 8 giờ.", "ok": False, "q": [168, 96, 135],
     "note": "Sign-in frequency chỉ bắt xác thực lại khi kết nối lại. Phiên đang mở không bị ngắt, nên không thay được Session Time Limits.",
     "s": {"ca": "freq"}},
    {"label": "Q135: GPO giới hạn phiên", "goal": "Phiên phải bị ngắt sau 8 giờ.", "ok": True, "q": [135, 70, 75],
     "note": "Session Time Limits trong GPO hoặc Intune chạy trên host nên ngắt được phiên.",
     "s": {"pol": "limit"}},
]


def s(i, tool, en, kw, vi, why, q=()):
    return {"id": i, "tool": tool, "en": en, "kw": kw, "vi": vi, "why": why, "q": list(q)}


SORT = [
    s("offices", "ca", "Users must be able to connect to the session hosts from only the Seattle and Vancouver offices.", "from only the Seattle and Vancouver offices",
      "Chỉ kết nối được từ hai văn phòng.", "Vị trí của người dùng được xét lúc đăng nhập, bằng named location. NSG không thấy IP của người dùng AVD.", [108]),
    s("onprem", "ca", "Only users from the on-premises network can connect to the managed resources in the host pool.", "Only users from the on-premises network",
      "Chỉ người dùng ở mạng công ty mới kết nối được.", "Vẫn là vị trí người dùng, dù đề có nhắc VPN và Azure Firewall để đánh lạc hướng.", [142]),
    s("reauth", "ca", "Users must reauthenticate every eight hours.", "reauthenticate",
      "Người dùng phải xác thực lại mỗi 8 giờ.", "Session control: Sign-in frequency.", [168, 96, 20]),
    s("mfa", "ca", "All the connections to the host pool must require multi-factor authentication (MFA).", "multi-factor authentication (MFA)",
      "Mọi kết nối phải có MFA.", "Grant control: Require multifactor authentication.", [66]),
    s("pwless", "ca", "When users connect to the deployment, they must authenticate by using passwordless authentication.", "passwordless authentication",
      "Bắt buộc xác thực không mật khẩu.", "Grant: Require authentication strength.", [115]),
    s("compliant", "ca", "Users must connect only from devices that are marked as compliant.", "marked as compliant",
      "Chỉ thiết bị đạt chuẩn mới được kết nối.", "Compliance policy đánh giá thiết bị, Conditional Access mới là nơi chặn (Grant).", [110]),
    s("browser", "ca", "Users who use a web browser to sign in must use the Microsoft Authenticator app.", "to sign in must use",
      "Đăng nhập bằng trình duyệt thì phải dùng Authenticator.", "Conditions: Client apps = Browser, Grant: Require MFA.", [101]),
    s("copypaste", "rdp", "Users must be prevented from copying and pasting between App1 and their local device.", "copying and pasting between App1 and their local device",
      "Không copy/paste giữa App1 và máy của họ.", "Clipboard redirection, cả hai chiều: `redirectclipboard:i:0`.", [122]),
    s("copyfiles", "rdp", "Users must be prevented from copying files between a session and their computers. The solution must minimize administrative effort.", "between a session and their computers",
      "Không copy file giữa phiên và máy tính, ít công nhất.", "Tắt drive redirection (và clipboard) ở một chỗ là host pool.", [217]),
    s("scale", "rdp", "The scale factor of the remote session must be set to 125 percent.", "scale factor",
      "Đặt tỉ lệ hiển thị 125%.", "Display settings: `desktopscalefactor:i:125`.", [57]),
    s("resolution", "rdp", "App1 must run in a remote session that has a resolution of 1280 x 1024.", "resolution",
      "Phiên có độ phân giải 1280 x 1024.", "Display settings của host pool.", [185]),
    s("linux", "rdp", "Users on Linux devices must be able to sign in to Microsoft Entra joined session hosts.", "Linux devices",
      "Máy Linux đăng nhập được host Entra joined.", "Nghe như chuyện đăng nhập nên dễ chọn CA. Đây là cách client xác thực tới host: `targetisaadjoined:i:1`.", [289, 261, 300]),
    s("audio", "rdp", "Audio output redirection must be disabled for the host pool.", "Audio output redirection",
      "Tắt chuyển hướng âm thanh.", "Device redirection: `audiomode:i:2`.", [338]),
    s("limit3h", "gpo", "User sessions must be limited to three hours.", "sessions must be limited",
      "Phiên chỉ dài tối đa 3 giờ.", "Session Time Limits. Không phải sign-in frequency, vì cái đó không ngắt phiên.", [135]),
    s("idle", "gpo", "Idle sessions must be disconnected after 30 minutes.", "Idle sessions",
      "Ngắt phiên rảnh sau 30 phút.", "Session Time Limits. RDP Properties (cả Session behavior lẫn Advanced) không có mục này.", [68, 69, 70, 75]),
    s("signout", "gpo", "Users must be signed out automatically when they disconnect from a session.", "signed out automatically when they disconnect",
      "Ngắt kết nối là đăng xuất luôn.", "Set time limit for disconnected sessions, trong Session Time Limits.", [93, 91, 92, 94]),
    s("screencap", "gpo", "Screen capture protection must be enabled for the session hosts.", "Screen capture protection",
      "Bật chống chụp màn hình.", "Template AVD trong GPO/Intune. RDP Properties không có mục này.", [86]),
    s("watermark", "gpo", "Session hosts must have watermarking enabled.", "watermarking",
      "Bật watermark (mã QR) trên phiên.", "Cũng là template AVD trên session host, giống screen capture protection.", [99, 112]),
    s("edge", "gpo", "The security settings of Microsoft Edge must be configured on the hybrid joined personal desktops.", "settings of Microsoft Edge",
      "Cấu hình bảo mật Edge trên desktop hybrid joined.", "GPO on-prem hoặc Intune configuration profile. Compliance policy thì không.", [138, 139, 140]),
    s("localadmin", "gpo", "Each user must be added automatically to the local Administrators group on the domain-joined virtual machine to which the user signs in.", "local Administrators group",
      "Người dùng tự vào nhóm Administrators cục bộ.", "Group Policy Preferences: Local Users and Groups. Role Azure không đổi được nhóm cục bộ này.", [76]),
    s("oneway", "gpo", "Users must be prevented from copying from a session host to a local device, but must be able to paste from the local device to the session.", "but must be able to paste",
      "Chặn copy ra, vẫn cho dán vào.", "Chỉ policy trên host chọn được chiều (Restrict clipboard transfer from server to client). RDP Properties tắt cả hai chiều.", [102]),
    s("applocker", "gpo", "Users must be able to run only published applications on the session hosts.", "run only published applications",
      "Chỉ chạy được ứng dụng đã publish.", "AppLocker policy trên session host, triển khai bằng GPO hoặc Intune.", [71]),
    s("langpack", "gpo", "Windows must not remove unused language packs from the session hosts.", "language packs",
      "Windows không được tự gỡ gói ngôn ngữ.", "Group Policy chặn dọn language pack không dùng.", [206]),
    s("internet", "net", "Users must be prevented from accessing the internet from sessions. The session hosts must be able to access the required Microsoft services.", "accessing the internet from sessions",
      "Phiên không ra Internet, host vẫn tới dịch vụ Microsoft.", "Outbound từ subnet: Allow service tag, rồi Deny Internet.", [35, 26, 36, 37]),
    s("m365", "net", "Traffic between the session hosts and Microsoft 365 must be allowed explicitly.", "Traffic between the session hosts and Microsoft 365",
      "Cho phép tường minh lưu lượng tới Microsoft 365.", "Lưu lượng của host: NSG với service tag, hoặc Azure Firewall với FQDN tag.", [328]),
    s("rdp3389", "net", "Inbound connections from the internet to TCP port 3389 on the session hosts must be blocked.", "TCP port 3389",
      "Chặn cổng 3389 từ Internet vào host.", "Có chữ RDP nhưng đây là cổng mạng, nên là NSG. Người dùng AVD vẫn vào được vì không cần cổng inbound."),
    s("fqdn", "net", "Outbound traffic from the session hosts must be filtered by fully qualified domain name (FQDN).", "Outbound traffic",
      "Lọc lưu lượng ra theo tên miền.", "Nhóm mạng. Lọc theo FQDN thì cụ thể là Azure Firewall, NSG chỉ lọc IP, cổng và service tag."),
    s("extensions", "azp", "Only approved virtual machine extensions can be installed on the session hosts.", "approved virtual machine extensions",
      "Chỉ cài VM extension đã duyệt.", "Extension là tài nguyên Azure. Group Policy chỉ quản lý bên trong Windows.", [225]),
    s("regions", "azp", "Administrators must be able to create session host virtual machines only in the East US region.", "create session host virtual machines only in",
      "Chỉ được tạo VM ở East US.", "Policy built-in Allowed locations. Đừng nhầm với location của Conditional Access: ở đây là vị trí tài nguyên."),
    s("tags", "azp", "Every virtual machine that is created in Sub1 must have a CostCenter tag.", "must have a CostCenter tag",
      "Mọi VM tạo ra phải có tag CostCenter.", "Quy tắc cho tài nguyên Azure."),
]

# ---------- exam-format drill ----------
DRILL = []
BASE = "You have an Azure Virtual Desktop deployment that contains a host pool named Pool1."


def mcq(i, fam, chip, stem, vi, opts, why, q):
    DRILL.append({"id": i, "fam": fam, "chip": chip, "kind": "mcq", "stem": stem, "vi": vi, "opts": opts, "why": why, "qids": q})


def yn(i, fam, chip, stem, vi, rows, why, q):
    DRILL.append({"id": i, "fam": fam, "chip": chip, "kind": "yn", "vi": vi, "why": why, "qids": q,
                  "stem": stem + ["For each of the following solutions, select Yes if the solution meets the goal. Otherwise, select No."],
                  "rows": [{"t": t, "ans": a, "why": w} for t, a, w in rows]})


def select(i, fam, chip, stem, vi, opts, rows, why, q):
    DRILL.append({"id": i, "fam": fam, "chip": chip, "kind": "select", "stem": stem, "vi": vi, "why": why, "qids": q,
                  "rows": [{"label": l, "opts": opts, "ans": a if isinstance(a, list) else [a], "why": w} for l, a, w in rows]})


F = "Người dùng đi vào hay phiên đi ra?"
CA, NSG, RDP, GPO = "a Conditional Access policy", "a network security group (NSG)", "the RDP Properties of Pool1", "a Group Policy Object (GPO)"
mcq("net-office", F, "Câu 1",
    [BASE, "Users connect to the session hosts over the internet from offices in Paris and Lyon, and from home.", "You need to ensure that the users can connect to the session hosts from only the Paris and Lyon offices.", "What should you use?"],
    "Giới hạn nơi người dùng được kết nối.",
    [[CA, "Named location cho hai văn phòng, chặn các vị trí còn lại."], [NSG, "Người dùng nối tới gateway của Microsoft, NSG trên subnet không thấy IP của họ."],
     [RDP, "RDP Properties không có điều kiện vị trí."], [GPO, "GPO chạy sau khi phiên đã mở trên host."]],
    "Chiều đi VÀO của người dùng do Conditional Access quyết định.", [108])
mcq("net-internet", F, "Câu 2",
    [BASE, "Users connect to the session hosts from offices in Paris and Lyon.", "You need to prevent the users from accessing the internet from their Azure Virtual Desktop sessions. The session hosts must be allowed to access all the required Microsoft services.", "What should you use?"],
    "Phiên không ra được Internet. Cùng bối cảnh với câu 1 nhưng ngược chiều.",
    [[NSG, "Rule outbound: Allow service tag của AVD, rồi Deny Internet."], [CA, "CA chỉ xét đăng nhập vào ứng dụng dùng Entra ID, không lọc lưu lượng của host."],
     [RDP, "RDP Properties chỉ điều khiển chuyển hướng và hiển thị (Q26)."], ["the address space of the virtual network", "Address space chỉ là dải IP private (Q36)."]],
    "Chiều đi RA của session host do NSG hoặc Azure Firewall quyết định.", [35, 26, 36])
mcq("net-vpn", F, "Câu 3",
    ["You have an on-premises network that connects to an Azure virtual network by using a site-to-site VPN. The virtual network contains an Azure Firewall instance and the session hosts of an Azure Virtual Desktop host pool named Pool1.",
     "You need to ensure that only users from the on-premises network can connect to Pool1. The solution must minimize administrative effort.", "What should you configure?"],
    "Đề nhắc VPN và Firewall, nhưng yêu cầu vẫn là vị trí của người dùng.",
    [[CA, "Named location là IP public của công ty."], ["an Azure Firewall rule", "Kết nối AVD tới gateway của Microsoft, không đi qua firewall này."],
     ["a network security group (NSG) rule", "Cùng lý do với firewall."], ["a user-defined route", "Route chỉ đổi đường đi của lưu lượng trong VNet."]],
    "Thấy VPN và Firewall trong đề đừng vội chọn mạng. Hãy hỏi: ai bị giới hạn, người dùng hay session host?", [142])
mcq("net-3389", F, "Câu 4",
    [BASE, "The session hosts have public IP addresses.", "You need to block direct Remote Desktop connections from the internet to the session hosts. Users must still be able to connect by using Azure Virtual Desktop.", "What should you use?"],
    "Chặn RDP trực tiếp từ Internet, người dùng AVD vẫn vào bình thường.",
    [[NSG, "Deny inbound TCP 3389 từ Internet. AVD dùng reverse connect nên không cần cổng inbound."], [CA, "CA không áp cho kết nối thẳng tới IP public của VM kiểu này, cổng 3389 vẫn mở."],
     [RDP, "Có chữ RDP nhưng chỉ áp cho kết nối đi qua AVD."], ["RDP Shortpath", "Shortpath tối ưu đường truyền, không chặn gì."]],
    "Kết nối thẳng tới IP của VM thì NSG chặn được. Kết nối qua AVD thì NSG không thấy vị trí người dùng.", [])

F = "Cùng nói về thời gian"
mcq("time-reauth", F, "Câu 1",
    [BASE, "The session hosts are joined to an on-premises Active Directory domain named contoso.com.", "You need to ensure that users must reauthenticate every eight hours.", "What should you configure?"],
    "Xác thực lại mỗi 8 giờ.",
    [[CA, "Session control: Sign-in frequency = 8 giờ."], ["a Group Policy Object (GPO) in contoso.com", "GPO ngắt được phiên nhưng không đặt chu kỳ xác thực của Entra ID."],
     [RDP, "Không có thiết lập nào về chu kỳ xác thực."], ["just-in-time (JIT) VM access", "JIT mở cổng quản trị, không dành cho người dùng AVD."]],
    "reauthenticate, sign-in → Conditional Access.", [168, 96, 20])
mcq("time-limit", F, "Câu 2",
    [BASE, "The session hosts are joined to an on-premises Active Directory domain named contoso.com.", "You need to limit user sessions to eight hours.", "What should you configure?"],
    "Phiên dài tối đa 8 giờ. Chỉ khác câu 1 ở một động từ.",
    [["a Group Policy Object (GPO) in contoso.com", "Set time limit for active Remote Desktop Services sessions."], [CA, "Sign-in frequency không ngắt phiên đang mở."],
     [RDP, "RDP Properties không có giới hạn thời gian phiên."], ["the properties of the workspace", "Workspace chỉ gom application group."]],
    "limit sessions, idle, disconnect → Session Time Limits trên host.", [135])
mcq("time-disc", F, "Câu 3",
    [BASE, "You need to ensure that users are signed out automatically when they disconnect from a session.", "Which Group Policy settings should you configure?"],
    "Đã biết là GPO, giờ chọn đúng nhánh.",
    [["Session Time Limits", "Set time limit for disconnected sessions."], ["Security", "Chứa cài đặt bảo mật kết nối, không có thời gian (Q91)."],
     ["Remote Session Environment", "Chứa cài đặt hiển thị và môi trường (Q92)."], ["Connections", "Cho phép kết nối, số kết nối, reconnect (Q94)."]],
    "Mọi thứ về thời gian phiên đều ở Session Time Limits.", [93, 91, 92, 94])
yn("time-idle", F, "Câu 4 (Yes/No)",
   ["You have an Azure Virtual Desktop host pool named Pool1. The session hosts are joined to a Microsoft Entra Domain Services managed domain.", "You need to configure an idle session timeout for users that connect to Pool1."],
   "Đặt idle timeout, host join Entra Domain Services.",
   [["You modify the AADDC Users GPO.", "Yes", "Session Time Limits có trong User Configuration (Q68)."],
    ["You modify the AADDC Computers GPO.", "Yes", "Cũng có trong Computer Configuration (Q69)."],
    ["You modify the Session behavior settings in the RDP Properties of Pool1.", "No", "Tên nghe hợp lý, nhưng chỉ có reconnect, bandwidth, compression (Q70)."],
    ["You configure the sign-in frequency in a Conditional Access policy.", "No", "Sign-in frequency là chu kỳ xác thực, không theo dõi phiên rảnh."]],
   "Bẫy lớn nhất là Session behavior trong RDP Properties.", [68, 69, 70, 75])

F = "Chống lộ dữ liệu"
CFG, COMP = "a configuration profile in Microsoft Intune", "a compliance policy in Microsoft Intune"
INT = "You have an Azure Virtual Desktop host pool named Pool1. The session hosts are enrolled in Microsoft Intune."
mcq("dlp-both", F, "Câu 1",
    [INT, "You need to prevent users from copying files between a session and their computers. The solution must minimize administrative effort.", "What should you use?"],
    "Chặn copy file giữa phiên và máy tính, ít công nhất.",
    [[RDP, "Tắt drive và clipboard redirection ở một chỗ."], [CFG, "Làm được về kỹ thuật, nhưng nhiều công hơn RDP Properties."],
     [COMP, "Chỉ đánh giá thiết bị, không chặn redirection."], [CA, "Chỉ kiểm soát đăng nhập."]],
    "Cả hai chiều + ít công → RDP Properties.", [217, 122])
mcq("dlp-oneway", F, "Câu 2",
    [INT, "You need to prevent users from copying text from a session to their local device. The users must still be able to paste text from their local device to the session.", "What should you use?"],
    "Chặn copy ra, vẫn cho dán vào.",
    [[CFG, "Restrict clipboard transfer from server to client."], [RDP, "`redirectclipboard:i:0` tắt cả hai chiều, nên không dán vào được nữa."],
     [COMP, "Compliance policy không cấu hình clipboard."], [CA, "Chỉ kiểm soát đăng nhập."]],
    "Chỉ một chiều → policy trên host. Q102 của đề cũng chọn configuration profile cho clipboard từ session host ra máy cục bộ.", [102])
mcq("dlp-screen", F, "Câu 3",
    [INT, "You need to prevent the content of sessions from being captured by screenshot tools on the local devices of users.", "What should you use?"],
    "Chống chụp màn hình trên máy người dùng.",
    [[CFG, "Enable screen capture protection, trong template Azure Virtual Desktop."], [RDP, "RDP Properties không có mục này, kể cả Display settings (Q86, Q104)."],
     [NSG, "NSG chỉ lọc gói tin."], [CA, "Chỉ kiểm soát đăng nhập."]],
    "Screen capture protection và watermarking đều bật trên session host bằng GPO hoặc Intune. Riêng Q104 không có lựa chọn này nên đáp án đề là thêm extension.", [86, 104])
mcq("dlp-compliant", F, "Câu 4",
    [INT, "Users connect from Windows devices that are evaluated by an existing Intune compliance policy.", "You need to prevent users from connecting to Pool1 if their device is not compliant.", "What should you create?"],
    "Thiết bị đã được chấm compliant hay chưa. Giờ cần chỗ để chặn.",
    [[CA, "Grant: Require device to be marked as compliant."], ["an additional compliance policy in Microsoft Intune", "Chỉ chấm điểm thêm lần nữa, không chặn kết nối."],
     [CFG, "Đặt thiết lập, không chặn đăng nhập."], ["a custom RDP property", "RDP property không đọc trạng thái compliance."]],
    "Compliance policy chấm điểm, Conditional Access chặn cửa.", [110, 140])

F = "Giải pháp có đạt không?"
yn("goal-internet", F, "Chặn Internet",
   [BASE, "You need to prevent users from accessing the internet from Azure Virtual Desktop sessions. The session hosts must be allowed to access all the required Microsoft services."],
   "Phiên không ra Internet, host vẫn tới dịch vụ Microsoft.",
   [["You configure rules in the network security group (NSG) linked to the subnet of the session hosts.", "Yes", "Allow service tag, Deny Internet (Q35)."],
    ["You configure the RDP Properties of the host pool.", "No", "Không lọc lưu lượng mạng (Q26)."],
    ["You modify the IP configuration of each session host.", "No", "Bỏ public IP vẫn chưa phải là lọc lưu lượng ra (Q37)."],
    ["You create a Conditional Access policy that blocks all locations.", "No", "Chặn luôn việc đăng nhập AVD, còn Internet trong phiên thì không liên quan."],
    ["You route outbound traffic to an Azure Firewall that allows only the WindowsVirtualDesktop FQDN tag and the other required endpoints.", "Yes", "UDR và Azure Firewall là cách thứ hai để lọc outbound."]],
   "Lưu lượng ra của host → NSG hoặc Azure Firewall.", [35, 26, 36, 37])
yn("goal-location", F, "Chỉ từ văn phòng",
   [BASE, "Users connect over the internet.", "You need to ensure that users can connect to Pool1 from only the main office."],
   "Chỉ kết nối được từ văn phòng chính.",
   [["You create a Conditional Access policy that blocks access from all locations except a named location for the main office.", "Yes", "Đúng công cụ cho vị trí người dùng (Q108)."],
    ["You add an inbound NSG rule that allows only the public IP address range of the main office.", "No", "Kết nối AVD không vào VNet theo chiều inbound."],
    ["You configure the Connection information settings in the RDP Properties of Pool1.", "No", "Không có điều kiện vị trí."],
    ["You create an Azure Policy assignment that uses the Allowed locations definition.", "No", "Allowed locations giới hạn region của tài nguyên Azure, không phải nơi người dùng ngồi."]],
   "Chữ location xuất hiện ở cả Conditional Access lẫn Azure Policy, nhưng nghĩa khác nhau.", [108, 142])
yn("goal-copy", F, "Chặn copy file",
   [INT, "You need to prevent users from copying files between a session and their computers."],
   "Chặn copy file giữa phiên và máy tính. Lần này không yêu cầu ít công nhất.",
   [["You disable drive and clipboard redirection in the RDP Properties of Pool1.", "Yes", "Cách nhanh nhất (Q217)."],
    ["You create an Intune configuration profile that blocks drive and clipboard redirection on the session hosts.", "Yes", "Cũng đạt. Khi hai nơi khác nhau, thiết lập chặt hơn thắng."],
    ["You create an Intune compliance policy.", "No", "Chỉ đánh giá (Q140)."],
    ["You configure an NSG rule that denies outbound traffic on TCP port 445.", "No", "Ổ đĩa chuyển hướng đi trong kênh RDP, không dùng SMB qua cổng 445."]],
   "Không có câu 'minimize administrative effort' thì cả RDP Properties lẫn configuration profile đều đạt.", [217, 122, 102])

F = "Trộn: một bộ lựa chọn cho mọi yêu cầu"
MIX = ["Azure Policy", "Conditional Access", "Group Policy", "NSG", "RDP Properties"]
MIXSTEM = ["You have an Azure Virtual Desktop deployment. The session hosts are joined to an on-premises Active Directory domain that syncs with a Microsoft Entra tenant.", "You need to meet the following requirements. The solution must minimize administrative effort.", "What should you use for each requirement?"]
select("mix-1", F, "Bộ 1", MIXSTEM, "Host join AD on-prem. Mỗi công cụ dùng đúng một lần.", MIX,
       [["Require MFA for all connections:", "Conditional Access", "Grant (Q66)."], ["Set the scale factor of sessions to 125 percent:", "RDP Properties", "Display settings (Q57)."],
        ["Disconnect idle sessions after 15 minutes:", "Group Policy", "Session Time Limits (Q68)."], ["Block access to the internet from sessions:", "NSG", "Outbound rule (Q35)."],
        ["Allow only approved VM extensions:", "Azure Policy", "Tài nguyên Azure (Q225)."]],
       "Đọc động từ và đối tượng: đăng nhập, kết nối, Windows, gói tin, tài nguyên.", [66, 57, 68, 35, 225])
select("mix-2", F, "Bộ 2", MIXSTEM, "Lần này có công cụ dùng nhiều lần, có công cụ không dùng.", MIX,
       [["Users must reauthenticate every six hours:", "Conditional Access", "Sign-in frequency (Q96)."], ["User sessions must end after six hours:", "Group Policy", "Session Time Limits (Q135)."],
        ["Users must connect from only the Boston office:", "Conditional Access", "Named location (Q108)."], ["Users must not copy and paste between a session and their local device:", "RDP Properties", "Clipboard redirection (Q122)."],
        ["Screen capture protection must be enabled:", "Group Policy", "Template AVD trên host (Q86)."]],
       "NSG và Azure Policy là mồi nhử ở bộ này.", [96, 135, 108, 122, 86])
select("mix-ca", F, "Bên trong CA", ["You have an Azure Virtual Desktop deployment.", "You plan to create Conditional Access policies that meet the following requirements.", "Which settings should you configure for each requirement?"],
       "Đã chọn Conditional Access, giờ chọn đúng phần của chính sách.", ["Conditions", "Grant", "Session", "Target resources"],
       [["Require MFA:", "Grant", "Q20, Q110."], ["Require that devices be marked as compliant:", "Grant", "Q110."], ["Reauthenticate every eight hours:", "Session", "Sign-in frequency (Q20)."],
        ["Apply the policy only to connections from outside the office:", "Conditions", "Locations."], ["Apply the policy only to users of the web client:", "Conditions", "Client apps = Browser (Q101)."],
        ["Apply the policy only to Azure Virtual Desktop:", "Target resources", "Tên cũ: Cloud apps or actions (Q66, Q95)."]],
       "Áp cho app nào → Target resources. Khi nào → Conditions. Yêu cầu gì để vào → Grant. Giữ phiên đăng nhập ra sao → Session.", [20, 66, 95, 101, 110])
select("mix-policy", F, "Bốn thứ tên Policy", ["You have an Azure Virtual Desktop deployment. The session hosts are hybrid joined and enrolled in Microsoft Intune.", "You need to identify which type of policy meets each of the following requirements.", "What should you use for each requirement?"],
       "Bốn thứ đều có chữ policy nhưng khác tầng.", ["Azure Policy", "Conditional Access policy", "Intune compliance policy", "Intune configuration profile"],
       [["Configure the security settings of Microsoft Edge on the session hosts:", "Intune configuration profile", "Đặt thiết lập (Q139)."], ["Mark devices that lack disk encryption as noncompliant:", "Intune compliance policy", "Đánh giá thiết bị."],
        ["Block connections from devices that are marked as noncompliant:", "Conditional Access policy", "Chặn cửa đăng nhập (Q110)."], ["Prevent the installation of unapproved VM extensions:", "Azure Policy", "Tài nguyên Azure (Q225)."]],
       "Configuration đặt thiết lập, compliance chấm điểm, Conditional Access chặn đăng nhập, Azure Policy quản tài nguyên.", [139, 140, 110, 225])

IDS = {t["id"] for t in TOOLS}
assert all(x["tool"] in IDS and x["kw"] in x["en"] for x in SORT), [x["id"] for x in SORT if x["kw"] not in x["en"]]
assert len({x["id"] for x in SORT}) == len(SORT) and len({d["id"] for d in DRILL}) == len(DRILL)
for d in DRILL:
    if d["kind"] == "select":
        assert all(a in r["opts"] for r in d["rows"] for a in r["ans"]), d["id"]

CTLLAB = {"tools": TOOLS, "pairs": PAIRS, "presets": PRESETS, "sort": SORT, "drill": DRILL}
