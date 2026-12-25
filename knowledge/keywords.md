# Từ khóa quyết định đáp án

<!-- Mỗi câu: "## Qnn" rồi các dòng "- cụm từ trong đề :: vì sao cụm từ này dẫn tới đáp án".
     Cụm từ phải có nguyên văn trong đề (phần câu hỏi, lựa chọn hoặc nhãn ô Hotspot/Yes-No), không phân biệt hoa thường.
     Web tô vàng cụm từ đó; ghi chú hiện sau khi kiểm tra đáp án. Kiểm tra: python3 tools/build_data.py báo cụm không khớp. -->

## Q1
- email discovery :: client tự tìm feed qua bản ghi DNS `_msradc` của domain email, giá trị là URL nên dùng bản ghi **TXT**
- iOS devices :: client mobile dùng feed ARM hiện tại: `.../api/arm/feeddiscovery`

## Q2
- Azure Active Directory Domain Services (Azure AD DS) managed domain :: session host phải domain join, mà domain controller của Azure AD DS cũng là DNS server
- What should you do first :: bước đầu tiên sau khi tạo Azure AD DS: trỏ **DNS của VNET1** về IP của domain controller

## Q3
- Remote Desktop client :: client Windows chạy trên Windows 10/11 (kể cả Home) và Windows 10 IoT Enterprise, không chạy trên Windows 8.1

## Q4
- Remote Desktop client app :: có bản cho Windows, macOS, iOS, Android → mọi loại thiết bị
- Remote Desktop web client :: web client không hỗ trợ điện thoại di động → chỉ tablet và laptop

## Q5
- minimize costs :: chọn dòng rẻ nhất vẫn đáp ứng: GPU (NV) chỉ cho pool đồ họa, pool Office/Teams dùng Dsv4
- virtual machine size :: đọc workload trong bảng: render/đồ họa → GPU, chữ **s** = hỗ trợ Premium SSD

## Q6
- minimum number of host pools :: một host pool chỉ có một image/cỡ VM: tách theo single-session, GPU; IT và Finance gộp được
- minimize costs :: gộp nhóm nào gộp được (Desktop + RemoteApp chung một pool) để có ít pool nhất

## Q7
- Each office connects directly to the internet :: lưu lượng AVD (reverse connect, HTTPS 443) đi thẳng ra Internet tới IP public của Microsoft, không qua VPN
- site-to-site VPN to Azure :: bẫy: session host ở Azure nhưng client không kết nối qua S2S VPN

## Q8
- existing virtual machines :: VM có sẵn cần cài agent, và agent đòi **registration key** của host pool
- What should you do first :: trước khi cài agent phải tạo (Generate) registration key

## Q9
- network latency :: đo độ trễ (RTT) từ vị trí người dùng tới các region
- best Azure region :: công cụ chọn region theo độ trễ: **Azure Virtual Desktop Experience Estimator**

## Q10
- Image1 must replicate in the South India region :: Compute Gallery có sẵn replication theo region của image version
- Changes to Image1 must be available :: dùng chung một image (không copy) → chỉ cần thêm target region trong SIG1

## Q11
- minimize costs :: chọn license rẻ nhất cho đúng loại session host trong bảng
- Windows 10 Pro :: Windows 10 Pro không có quyền AVD; Windows Server session host thì cần **RDS CAL**

## Q12
- 60,000 users :: quy mô rất lớn
- highest possible IOPS and the lowest latency :: hiệu năng cao nhất cho FSLogix → **Azure NetApp Files**

## Q13
- work from home :: người làm ở nhà không tính vào băng thông văn phòng
- do NOT establish a VPN connection to the office :: họ đi thẳng tới Azure, chỉ nửa ở văn phòng dùng đường văn phòng → Azure

## Q14
- joined to the Active Directory domain :: phải dùng DNS của AD (Server1, Server2), không dùng Azure DNS
- remains operational if a DNS server fails :: cấu hình hai DNS server
- Minimize administrative effort :: đặt DNS ở **cấp VNET2** thay vì từng VM

## Q15
- Storage Spaces Direct :: S2D cần các node thành **Failover Cluster**
- available if a single server fails :: cluster hai node cần witness để giữ quorum
- Minimize administrative effort :: witness kiểu cloud (storage account), không dựng thêm VM

## Q16
- You need to ensure that you can deploy the host pool :: so tổng vCPU với quota trong bảng: vượt quota → gửi **support request** tăng limit

## Q17
- Office 365 E1 :: Office 365 không có quyền Windows Enterprise
- Windows 10 multi-session :: cần license Windows Enterprise E3/E5 hoặc Microsoft 365 E3/E5
- minimize costs :: rẻ nhất trong các license đủ điều kiện: **Windows 10 Enterprise E3**

## Q18
- generalize :: VM đã generalize sẵn, chỉ việc tạo image trong Compute Gallery
- by using the Azure portal :: thứ tự phân cấp: gallery → image definition → image version

## Q19
- used by default :: VM mặc định lấy version cao nhất không bị "Exclude from latest"
- 1.1.0 :: để 1.1.0 là mới nhất phải loại **1.2.0** khỏi latest

## Q20
- prompted for multi-factor authentication (MFA) :: yêu cầu MFA nằm ở **Grant** controls
- reauthenticate every eight hours :: tần suất đăng nhập lại (sign-in frequency) nằm ở **Session** controls

## Q21
- stored on SSDs :: SSD → **Premium file shares** (FileStorage)
- switch between Transaction optimized and Cool :: tier Transaction optimized/Hot/Cool chỉ có ở **Standard general-purpose v2**
- minimize costs :: không dùng premium khi chỉ cần HDD

## Q22
- Azure NetApp Files :: thứ tự: account → capacity pool → AD connection → volume
- joined to the domain :: AD connection tới **domain on-premises**, không phải tới Azure AD
- user profile containers :: FSLogix dùng volume **SMB**, không phải NFS

## Q23
- session host requirements :: đọc bảng: CPU cao → F (compute), RAM cao → E (memory), đồ họa → N (GPU)

## Q24
- authentication requirements :: case yêu cầu xác thực lại định kỳ → cloud app Windows Virtual Desktop + session control **Sign-in frequency**

## Q25
- Windows 11 multi-session :: nhiều người dùng chung host → **Pooled**
- Evenly distributes :: chia đều phiên → **Breadth-first**

## Q26
- prevent users from accessing the internet :: cần lọc lưu lượng mạng (Azure Firewall/NSG)
- RDP Properties :: RDP Properties chỉ chỉnh redirect, màn hình, âm thanh: không lọc mạng → No

## Q27
- FSLogix profile containers :: FSLogix cần SMB share → đường dẫn UNC `\\...file.core.windows.net\share`

## Q28
- max session limit of 15 :: host đã đủ 15 phiên không nhận phiên mới
- Disconnected sessions are signed out immediately :: không có phiên disconnected chiếm chỗ
- New sessions :: host nhận phiên mới: Available, drain mode Off, chưa đầy

## Q29
- language packs :: trước khi cài language pack phải tắt task dọn appx
- modern apps :: task "Pre-staged app cleanup" xóa gói ngôn ngữ của modern app → **Disable-ScheduledTask**
- first :: chạy trước khi cài

## Q30
- must be installed on D :: phải đổi chữ D của Temporary Storage
- maintain the current performance :: pagefile phải quay về Temporary Storage sau khi đổi chữ ổ

## Q31
- unique names and security identifiers :: tên máy và SID riêng → generalize bằng **sysprep**

## Q32
- Location: West US :: session host phải tạo từ image có bản ở **cùng region** với host pool
- Host pool type: Personal :: loại pool không đổi điều kiện: image vẫn phải **generalized**, không dùng specialized

## Q33
- source for a version of Image1 :: nguồn của image version phải **cùng region** với image definition (East US), không phụ thuộc region của gallery

## Q34
- after you register the NetApp Resource Provider :: provider đã đăng ký, bắt đầu từ NetApp account
- FSLogix profile containers :: FSLogix cần volume SMB, nên phải có **Active Directory connection** trước khi tạo volume

## Q35
- prevent users from accessing the internet :: cần một lớp lọc lưu lượng ra ngoài
- required Microsoft services :: NSG có service tag (WindowsVirtualDesktop, AzureCloud…) để cho phép endpoint bắt buộc
- network security group (NSG) :: NSG trên subnet chặn được Internet và vẫn mở service tag → Yes

## Q36
- prevent users from accessing the internet :: cần một lớp lọc lưu lượng ra ngoài
- Address space :: address space chỉ là dải IP của VNet, không lọc lưu lượng → No

## Q37
- prevent users from accessing the internet :: cần một lớp lọc lưu lượng ra ngoài
- IP configuration :: đổi IP từng host không chặn được Internet → No

## Q38
- insufficient server, network, or client resources :: cần bộ đếm hiệu năng tách theo server/network/client: **RemoteFX Graphics** counters
- minimize how long it takes :: xem ngay trong phiên bằng **Performance Monitor**, không cần dựng Log Analytics

## Q39
- You need to ensure that you can create an Azure NetApp Files volume :: chưa có gì: đăng ký Azure NetApp Files → register provider → account → capacity pool

## Q40
- Azure AD DS :: tài khoản muốn join máy vào managed domain phải thuộc nhóm **AAD DC Administrators**
- What should you do first :: bước đầu là cấp quyền join domain cho Admin1

## Q41
- add a new data disk :: đĩa dữ liệu gắn vào **VM**, tức session host Host1, không phải host pool hay workspace

## Q42
- Each session host in HostPool2 can accept :: đọc `hostPoolType`: Personal → một người dùng/host
- The first time a user connects :: đọc `personalDesktopAssignmentType`: Automatic → được gán một desktop cố định

## Q43
- credits can be accumulated :: tích credit khi CPU thấp, burst khi CPU cao = **B-series** (burstable)
- above the purchased baseline :: baseline + burst là đặc trưng của dòng B

## Q44
- Windows 10 multi-session + Microsoft 365 Apps :: image này đã cài sẵn FSLogix, không cần cài agent
- share and file system permissions configured :: share đã sẵn quyền, còn lại là cấu hình **Profiles** (VHDLocations) trên session host
- What should you do next :: bước còn thiếu duy nhất

## Q45
- Minimize costs to store the image :: image chỉ là VHD lưu dạng blob → Standard GPv2 rẻ nhất
- Maximize performance of the profile containers :: FSLogix cần SMB nhanh nhất → Premium **FileStorage**

## Q46
- generalized Windows 10 disk images :: so định dạng trong bảng: Azure chỉ nhận **VHD fixed size**, không nhận VHDX/dynamic

## Q47
- user-specific and machine- specific information removed :: đã xóa thông tin riêng = **generalized** (sysprep xong), không phải specialized hay Audit mode

## Q48
- solid-state drives (SSDs) :: SSD → Premium
- Minimize administrative effort :: dịch vụ PaaS file share, không tự quản server
- Minimize cost :: rẻ hơn NetApp Files → **Azure Files Premium**

## Q49
- Windows credentials :: truy cập bằng tài khoản Windows cần AD auth bật trên storage và role SMB Share ở cấp share
- SMB Multichannel :: Multichannel chỉ có trên tài khoản **Premium** file share

## Q50
- Windows 10 session hosts :: host pool chỉ một image/OS, đang là Windows 10
- Windows 11 Desktop application group :: muốn desktop Windows 11 → phải **tạo host pool mới**

## Q51
- can connect to :: muốn kết nối cần **Desktop Virtualization User** trên app group của pool đó; quyền quản trị (Operator, Contributor) không cho kết nối

## Q52
- Address space: 10.10.0.0/16 :: subnet đã chiếm hết address space
- Subnet1 address range: 10.10.0.0/16 :: không còn chỗ cho GatewaySubnet và không sửa được subnet đang có VM
- What should you do first :: phải **mở rộng address space** của VNet trước rồi mới thêm GatewaySubnet

## Q53
- Location: East US :: app group chỉ đăng ký vào workspace **cùng location** với host pool; resource group không quan trọng

## Q54
- 20 session hosts :: số host bật lúc ramp-up = Minimum percentage of hosts × 20
- New user sessions will be distributed :: theo load-balancing của ramp-up trong hình (Breadth-first → chia đều)

## Q55
- minimize costs :: tính theo số người dùng **đồng thời** của một ca, không cộng các ca
- How many session hosts :: số host = người đồng thời ÷ người tối đa mỗi host; vCPU theo mức workload

## Q56
- will NOT use Cloud witness :: không có witness ngoài thì cần **3 node** để giữ quorum khi một node hỏng

## Q57
- scale factor :: scale factor nằm trong **RDP Properties**
- registration key :: tạo registration key ở **Overview** của host pool
- Start VM on connect :: bật trong **Properties** của host pool

## Q58
- create RemoteApp app groups :: chỉ cần quyền với app group → **Application Group Contributor**
- principle of least privilege :: không dùng Desktop Virtualization Contributor
- all the pools :: mỗi app group gắn với **một** host pool → số app group = số host pool

## Q59
- Location: West US :: image phải có bản ở **cùng region** West US
- Host pool type: Personal :: dù personal, session host vẫn phải từ image **generalized**

## Q60
- new on-premises network that has an IP address range of 192.168.11.0/24 :: dải on-prem mới phải được khai báo trong address space của **local network gateway** (LNGW1)
- Users on Host1 can successfully connect :: VPN đã chạy với dải cũ, chỉ thiếu route cho dải mới

## Q61
- Windows licenses were NOT applied :: license Windows là thuộc tính `LicenseType` của **máy ảo**
- PowerShell script :: sửa thuộc tính VM rồi gọi **Update-AzVM**, không phải các cmdlet Wvd

## Q62
- custom configuration :: custom configuration khi thêm session host là **ARM template**
- Azure portal :: portal đọc template qua URL → lưu ở **Blob Storage**

## Q63
- FSLogix user profiles :: FSLogix cần SMB → Premium account type **File shares**
- maximize resiliency :: Premium file shares chỉ có LRS/ZRS, cao nhất là **ZRS**

## Q64
- store the FSLogix profile containers :: cần cả hai lớp quyền: share-level (RBAC) và NTFS
- principle of least privilege :: **SMB Share Contributor** (không Elevated) + NTFS **Modify** (không Full control)

## Q65
- Microsoft Antimalware for Azure :: Antimalware for Azure cài dưới dạng **VM extension**

## Q66
- all the connections to the managed resources :: chọn cloud app **Azure Virtual Desktop** (Cloud apps or actions)
- require multi-factor authentication (MFA) :: bắt MFA ở **Grant** controls

## Q67
- Cloud apps or actions: Azure Virtual Desktop :: policy chỉ áp dụng khi vào AVD, không áp dụng cho Exchange hay app khác
- Grant: Grant access, Require multi-factor authentication :: không có condition location → mọi nơi đều bị hỏi MFA khi vào AVD

## Q68
- idle session timeout :: idle timeout là Session Time Limits trong **Group Policy**, cả User và Computer configuration
- AADDC Users GPO :: GPO có sẵn của Azure AD DS áp cho người dùng → Yes

## Q69
- idle session timeout :: idle timeout là Session Time Limits trong **Group Policy**, cả User và Computer configuration
- AADDC Computers GPO :: GPO có sẵn của Azure AD DS áp cho session host → Yes

## Q70
- idle session timeout :: idle timeout đặt bằng Group Policy trên session host
- Session behavior settings in the RDP Properties :: RDP Properties không có idle timeout → No

## Q71
- run only published applications :: chặn mọi exe khác ở cấp hệ điều hành → **AppLocker** trên session host
- Save As dialog box :: lỗ hổng do Windows, không phải do quyền Azure hay Conditional Access

## Q72
- Sign-in frequency 1 hour :: chỉ hỏi lại MFA khi lần xác thực trước đã quá **1 giờ**
- Conditions: 0 conditions selected :: không loại trừ nơi nào hay thiết bị nào

## Q73
- provide a group of pilot users access :: cấp quyền AVD = **role assignment** Desktop Virtualization User trên app group

## Q74
- Virtual Machine Contributor :: Admin1 đã tạo được VM
- add session hosts to Pool1 :: cần **registration token** và role **Session Host Operator** trên Pool1
- principle of least privilege :: không dùng Host Pool Contributor (rộng hơn)

## Q75
- idle session timeout :: idle timeout đặt bằng Group Policy trên session host
- Advanced settings in the RDP Properties :: thuộc tính RDP không có idle timeout → No

## Q76
- joined to the on-premises Active Directory domain :: máy AD on-prem → quản lý bằng **GPO**
- added automatically to the local Administrators group :: **Group Policy Preferences** → Local Users and Groups

## Q77
- manage security information for the tenant :: quyền **cả tenant** → role Entra **Security administrator** cho contoso.com
- principle of least privilege :: Security administrator thay vì Global administrator

## Q78
- syncs with Azure Active Directory (Azure AD) :: nhóm AVDusers on-prem đã sync, dùng được cho cả RBAC và NTFS
- access the FSLogix profile containers :: hai lớp quyền: **RBAC** trên storage1 và **NTFS** trên Profiles1

## Q79
- Start VM on connect :: dịch vụ AVD là bên bật VM
- service principal :: gán role cho service principal **Azure Virtual Desktop**

## Q80
- just-in-time (JIT) VM access :: JIT mở cổng bằng cách thêm rule vào **NSG**, nên VM phải có NSG trước
- What should you do first :: gán NSG cho các session host

## Q81
- managed identity :: managed identity là thuộc tính của **VM** (Host1, Host2)
- Clipboard redirection :: redirection đặt trong RDP Properties của **host pool**

## Q82
- Remote Desktop Connection (mstsc.exe) :: dùng client RDP cục bộ qua Bastion = **native client**
- Azure Command-Line Interface (CLI) :: kết nối bằng lệnh `az network bastion rdp`

## Q83
- Cloud Cache :: Cloud Cache có hai vị trí lưu, cả hai cần loại trừ
- Defender Antivirus exclusions :: đọc biến trong script: loại trừ VHD/VHDX theo đường dẫn share nào

## Q84
- subscription feed :: lấy feed xác thực với cloud app **Azure Virtual Desktop**
- single sign-on (SSO) enabled :: đăng nhập session host bằng SSO xác thực với **Microsoft Remote Desktop**

## Q85
- request access :: JIT gửi yêu cầu từ **Connect**, **Configuration** của VM và **Defender for Cloud**

## Q86
- screen capture protection :: bật bằng chính sách trên session host → **Group Policy** (admx của AVD)

## Q87
- Windows Defender Application Control (WDAC) :: policy XML phải chuyển sang **binary** rồi copy vào thư mục CodeIntegrity

## Q88
- per-user FSLogix profile settings :: thiết lập theo người dùng nằm dưới ObjectSpecific, tên khóa là **SID**

## Q89
- just-in-time (JIT) VM access :: JIT chỉ có trong **Defender for Servers Plan 2**
- minimize costs :: chọn gói rẻ nhất có JIT, Plan 1 không có

## Q90
- user-specific FSLogix container settings :: thiết lập theo user dùng **SID trong AD**, nên user phải là danh tính hybrid (sync từ on-prem)
- hybrid Microsoft Entra tenant :: so bảng: user cloud-only không có SID AD → No

## Q91
- signed out automatically when they disconnect :: cài đặt đúng là *Set time limit for disconnected sessions* trong Session Time Limits
- Security settings :: Security Settings không có giới hạn phiên → No

## Q92
- signed out automatically when they disconnect :: cài đặt đúng là *Set time limit for disconnected sessions* trong Session Time Limits
- Remote Session Environment :: nhánh này về hiển thị, RemoteFX → No

## Q93
- signed out automatically when they disconnect :: cài đặt đúng là *Set time limit for disconnected sessions*
- Session Time Limits :: đúng nhánh chứa giới hạn phiên ngắt kết nối → Yes

## Q94
- signed out automatically when they disconnect :: cài đặt đúng là *Set time limit for disconnected sessions* trong Session Time Limits
- Connections settings :: Connections chỉ về cho phép/số kết nối → No

## Q95
- authentication requirements :: case yêu cầu xác thực lại định kỳ → target **Azure Virtual Desktop** + session control **Sign-in frequency**

## Q96
- reauthenticate every six hours :: xác thực lại định kỳ = Sign-in frequency của **Conditional Access**
- What should you do first :: tạo Conditional Access policy

## Q97
- Users or workload identities: Group1 :: chỉ Group1 bị bắt MFA; user ngoài Group1 không bị hỏi
- number matching :: number matching đi kèm thông báo **push** của Authenticator, không có ở chế độ passwordless

## Q98
- onboarded to Microsoft Defender for Endpoint :: với image VDI, không onboard trước sysprep (trùng ID)
- all the new session hosts deployed by using Image1 :: đặt script onboarding trong image và chạy ở **lần khởi động đầu tiên**

## Q99
- watermarking enabled :: watermark chỉ áp dụng khi kết nối qua dịch vụ AVD bằng client hỗ trợ
- Which users can connect to Host1 and Host2 :: so bảng: host có public IP còn có thể RDP trực tiếp, không qua AVD

## Q100
- number matching :: number matching là tính năng của **Microsoft Authenticator**
- Microsoft Entra joined :: cấu hình phương thức xác thực ở **Microsoft Entra admin center**, không trên từng session host

## Q101
- Microsoft Authenticator app :: bắt MFA ở Grant
- web browser :: điều kiện theo loại client → **Client apps** (Browser)

## Q102
- clipboard to copy and paste from a session host to a local device :: session host đã enroll Intune → **configuration profile** trong Intune
- identified as security risks :: chặn web theo threat intelligence → **web content filtering** của Defender for Endpoint
- minimize administrative effort :: dùng các công cụ đã có (Intune, Defender), không cấu hình tay

## Q103
- joined to Contoso.com :: session host join AD DS → chỉ user **sync từ AD** đăng nhập được
- partner company :: user khách (fabrikam) và user cloud-only không có tài khoản AD

## Q104
- screen capture protection :: không có trong RDP Properties; bật trên session host
- minimize administrative effort :: theo đáp án gốc: thêm **extension** thay vì sửa policy từng máy

## Q105
- require that administrators use the Azure portal :: RDP vào VM ngay trên portal = **Azure Bastion**

## Q106
- AADDC Computers GPO :: với policy RDS, **Computer Configuration thắng** User Configuration khi trùng
- How long after connecting :: đọc giới hạn *active session* trong bảng của AADDC Computers

## Q107
- app attach :: cần **cả hai**: được gán desktop của Pool1 và được gán gói app attach
- sign in to Host1 and access Microsoft XML Notepad :: thiếu một trong hai điều kiện → No

## Q108
- from only the Seattle and Vancouver offices :: giới hạn theo vị trí = **Conditional Access** với named locations
- over the internet :: lưu lượng tới dịch vụ AVD không đi qua NSG/Firewall của bạn

## Q109
- desktop modifications fail to appear :: profile không được lưu = user đang bị FSLogix loại trừ
- minimize the impact on other user profiles :: Exclude thắng Include; chỉ gỡ User1 khỏi nhóm đang bị exclude

## Q110
- Require multifactor authentication (MFA) :: MFA là **Grant** control
- marked as compliant :: thiết bị compliant cũng là **Grant** control

## Q111
- hybrid tenant :: host join AD DS chỉ cho user hybrid; host Entra joined cho mọi user Entra, kể cả guest
- Which users can sign in :: so loại join trong bảng host pool với loại tài khoản

## Q112
- watermark protected :: watermark có trên client Windows, macOS, iOS, Android và **web client**

## Q113
- Microsoft Entra Kerberos :: Entra Kerberos cho Azure Files chỉ hỗ trợ **user hybrid** (sync từ AD)
- sync status :: user chưa sync hoặc cloud-only không dùng được

## Q114
- assign share permissions to Microsoft Entra accounts :: bật **identity source** (Azure AD DS) cho Azure Files
- FSLogix profile containers :: FSLogix cần SMB → storage account **Premium file shares**

## Q115
- passwordless authentication :: bắt passwordless = Conditional Access **Policies** + **Authentication strengths**

## Q116
- security requirements for Defender for Endpoint :: onboarding VDI: script chạy lúc khởi động đầu tiên hoặc **GPO** chạy script từ share; không chạy trước sysprep

## Q117
- security requirements :: case yêu cầu xác thực mạnh theo loại client → Resources + **Client apps** + Grant

## Q118
- certificate-based authentication :: CBA chỉ hoạt động với user nằm trong **Target** của policy
- Users: Group 1 :: CAPolicy1 chỉ bắt MFA cho Group1

## Q119
- Controlled folder access :: chống ransomware → **Virus & threat protection**
- Reputation-based protection :: SmartScreen → **App & browser control**

## Q120
- backed up once a day to Vault1 :: một storage account chỉ đăng ký với **một** vault
- back up share1 to Vault2 :: phải dừng backup ở Vault1, **unregister** storage1 rồi mới cấu hình Vault2

## Q121
- appear in the Remote Desktop client as :: tên hiển thị = FriendlyName của **application** → `Update-AzWvdApplication`

## Q122
- copying and pasting :: copy/paste = **clipboard redirection**, tắt trong **RDP Properties** của host pool

## Q123
- listed in the Remote Desktop client :: app chỉ hiện khi app group **được gán cho user** và **đăng ký vào workspace**

## Q124
- calling and meeting features are disabled :: gọi/họp trên AVD cần media optimization → **WebRTC Redirector Service** trên session host

## Q125
- Application Masking rule sets :: rule áp dụng trên máy **chạy ứng dụng**, tức session host
- To where should you copy the rule sets :: thư mục `C:\Program Files\FSLogix\Apps\Rules` trên **mọi session host**

## Q126
- restore the default Remote Desktop client settings and unsubscribe from all workspaces :: reset client MSRDC = `msrdcw.exe /reset`

## Q127
- only contains user settings :: GPO chỉ có User Configuration
- links Policy1 to WVDHostsOU :: link vào OU **máy tính** → phải bật **loopback processing** để phần user áp dụng

## Q128
- do not have the ability to install applications :: không cài được client → **web client** qua trình duyệt (Edge)

## Q129
- only the members of AVDusers can establish Azure Virtual Desktop sessions :: quyền mở phiên = **gán vào application group**

## Q130
- only private IP addresses :: không có IP public để RDP thẳng
- by using the Azure portal :: RDP qua portal = **Azure Bastion**

## Q131
- name of the executable file is different for each version :: FilePath của application không sửa được → xóa rồi tạo lại
- user experience remains the same :: tạo lại RemoteApp cùng tên: `Remove-AzWvdApplication` + `New-AzWvdApplication`

## Q132
- containerized applications without installing :: ứng dụng container hóa, không cài vào OS = **MSIX app attach**

## Q133
- minimize network latency :: storage: **private endpoint** đi trên backbone
- network utilization of the session hosts during peak hours is 95% :: mạng của host gần nghẽn → tăng **băng thông** (cỡ VM / accelerated networking)

## Q134
- Application Masking :: rule và assignment chỉ cần **copy** vào thư mục Rules trên session host
- configured to use FSLogix profiles :: FSLogix đã cài sẵn, không cần cài agent

## Q135
- joined to an on-premises Active Directory domain :: quản lý bằng **GPO** của domain
- limit user sessions to three hours :: giới hạn thời lượng phiên = Session Time Limits trong Group Policy

## Q136
- MSIX app attach :: thứ tự: chứng chỉ ký → MSIX package → MSIX **image** (VHD/CIM) → upload **image** lên share
- before you publish App1 :: dừng ở bước upload, chưa thêm vào host pool

## Q137
- syncs to an Azure Active Directory (Azure AD) tenant :: AD on-prem có sync → storage1 **join domain contoso.com** (AD DS auth)
- principle of least privilege :: share-level role **SMB Share Contributor** cho Group1

## Q138
- hybrid joined to the on-premises domain :: máy nhận **GPO** của domain on-prem → Yes
- security settings for the Microsoft Edge :: cấu hình Edge qua ADMX/GPO hoặc Intune configuration profile

## Q139
- enrolled in Microsoft Intune :: máy đã enroll Intune
- configuration profile :: configuration profile **cấu hình** được Edge → Yes

## Q140
- enrolled in Microsoft Intune :: máy đã enroll Intune
- compliance policy :: compliance policy chỉ **đánh giá**, không cấu hình → No

## Q141
- sign users out of a specific session host :: `Remove-AzWvdUserSession` thuộc **Az.DesktopVirtualization**

## Q142
- only users from the on-premises network :: giới hạn theo vị trí = **Conditional Access** named location
- minimize administrative effort :: lưu lượng tới dịch vụ AVD không đi qua Firewall/NSG của bạn

## Q143
- calling and meeting features :: media optimization cần 3 thứ **trên VM**: registry IsWVDEnvironment, WebSocket/WebRTC service, Teams desktop app
- Remote Desktop client :: client Windows đã có sẵn phần cần thiết, không cài thêm ở máy người dùng

## Q144
- Cloud Cache :: Cloud Cache dùng **CCDLocations**, không được để VHDLocations cùng tồn tại → xóa VHDLocations

## Q145
- not used for specific users :: đưa user vào nhóm local **FSLogix Profile Exclude List** trên session host

## Q146
- Application Masking rule :: assignment cho **user** ưu tiên hơn group; group cụ thể thắng Everyone

## Q147
- hybrid joined to the on-premises domain :: máy join AD on-prem, không join Azure AD DS
- Azure AD DS managed domain :: GPO ở Azure AD DS không áp dụng cho các máy này → No

## Q148
- web browser :: web client không hỗ trợ Internet Explorer và trình duyệt trên iOS/Android
- preferred browser :: so hệ điều hành và trình duyệt trong bảng

## Q149
- available to everyone who sign in to the devices :: cài per-machine: `msiexec ... ALLUSERS=1`

## Q150
- Maximize read and write performance :: hiệu năng cao nhất cho FSLogix → **Azure NetApp Files**
- users and groups stored in contoso.com :: volume SMB của NetApp join được AD DS contoso.com

## Q151
- Microsoft EndPoint Manager :: Intune chỉ quản lý máy đã enroll
- domain-joined to: On-premises contoso.com domain :: máy AD on-prem muốn enroll Intune phải là **hybrid Azure AD-joined**

## Q152
- maximum number of concurrent user sessions :: = số VM × max session limit trong exhibit
- first five user sessions :: Depth-first dồn phiên vào **một host** cho tới khi đầy

## Q153
- path to where the user profiles are stored :: đường dẫn profile container = **VHDLocations**
- minimize administrative effort :: một vị trí, không dùng Cloud Cache (CCDLocations)

## Q154
- ephemeral disks :: ổ OS mất dữ liệu khi reimage → cần **FSLogix** để giữ profile và cache OneDrive
- OneDrive for Business :: trên multi-session cài OneDrive **per-machine**

## Q155
- RDP Shortpath :: Shortpath do dịch vụ TermService lắng nghe, chạy trong **svchost.exe**

## Q156
- exclude specific folders :: danh sách thư mục loại trừ = **redirections.xml**
- distribute the file to each session host automatically :: **RedirXMLSourceFolder** trỏ tới share chứa file

## Q157
- source for a new image version :: quy trình: deploy VM từ image cũ → cập nhật App1 → sysprep → capture thành image version mới
- update for App1 :: cập nhật **trước** sysprep

## Q158
- Profile Containers and Office Containers :: Profile và ODFC có nhóm Include/Exclude **riêng**
- local groups :: mỗi host xét nhóm local của chính nó; **Exclude thắng Include**

## Q159
- screen capture protection :: theo đáp án gốc, mọi client trong bảng đều kết nối được desktop; RemoteApp tùy client hỗ trợ
- Which users can connect :: so loại client trong bảng

## Q160
- low-latency SSD drives :: SSD → storage account **Premium file shares**
- Server Message Block (SMB) authentication :: cần file share SMB và xác thực danh tính (Kerberos)
- joined to Azure AD :: host Entra joined → xác thực **Microsoft Entra Kerberos**

## Q161
- Cloud Cache :: Cloud Cache dùng **CCDLocations** (MULTI_SZ, nhiều vị trí), không VHDLocations
- registry settings :: kèm `Enabled = 1` để bật Profile Container

## Q162
- configure an Azure Azure NetApp Files account :: account đã có: capacity pool → AD connection → volume

## Q163
- tested before reaching general availability :: bản cập nhật dịch vụ thử trước = **validation environment**
- minimal impact :: chọn pool **nhỏ** (Pool2, 20 user)
- No new host pools can be created :: bật validation trên pool đang có

## Q164
- joined to Domain1 :: storage1 phải **join Domain1** (AD DS auth)
- enable support for FSLogix :: share1 cần quyền **NTFS** cho người dùng

## Q165
- application masking :: máy quản trị cần Rule Editor (cả Java) + Apps; session host chỉ cần **FSLogixAppsSetup.exe**
- Minimize the components :: không cài Rule Editor lên session host

## Q166
- external users :: per-user access pricing dành cho người dùng bên ngoài
- per-user access pricing :: chỉ áp dụng cho session host **Windows client OS** (Enterprise, multi-session), không Windows Server

## Q167
- available only during a user session :: ứng dụng mount khi đăng nhập, gỡ khi đăng xuất = **app attach**

## Q168
- reauthenticate every eight hours :: Sign-in frequency của **Conditional Access**
- minimize administrative effort :: một policy trong Entra admin center

## Q169
- private IP addresses only :: cần dịch vụ trung gian vào VNet
- Azure Command-Line Interface (CLI) and the Remote Desktop client :: native client của **Bastion**, cần SKU **Standard**

## Q170
- cloud-only user accounts :: không có AD DS → không dùng NetApp Files (cần AD)
- joined to contoso.com :: host Entra joined + Azure Files (Entra Kerberos); đường dẫn profile = **VHDLocations**

## Q171
- Per-user access pricing :: per-user access bật ở cấp subscription, tính phí khi user kết nối
- Costs must be minimized :: không mua license, không tạo pool mới → chỉ cần **gán Fabrikam vào app group**
- What should you do first :: Sub1 đã có AVD, bước đầu là cấp quyền truy cập

## Q172
- app attach :: app attach hỗ trợ Windows 10/11 **Enterprise** và multi-session; không hỗ trợ Windows Server

## Q173
- Microsoft Entra authentication for Remote Desktop Protocol (RDP) :: bật `isRemoteDesktopProtocolEnabled` trên service principal **Windows Cloud Login**
- single sign-on (SSO) :: SSO cho AVD dựa trên app Windows Cloud Login (trước là Microsoft Remote Desktop)

## Q174
- FSLogix application rule sets :: rule set gán theo **SID AD** → chỉ user **hybrid** (sync)
- Microsoft Entra joined :: user cloud-only/guest không có SID AD

## Q175
- MSI installer package :: MSI → MSIX Packaging Tool → gói MSIX
- MSIX image :: msixmgr.exe đưa gói MSIX vào **VHDX**, lưu trên Azure Files rồi thêm vào host pool

## Q176
- prevent specific folders from syncing :: danh sách loại trừ thư mục = **redirections.xml**

## Q177
- server operating system SKUs :: hỗ trợ Windows Server
- cloud-based storage :: lưu profile trên cloud
- OneDrive for Business in pooled host pools :: FSLogix hỗ trợ OneDrive trên pooled → **FSLogix profile containers**

## Q178
- only if the user profile is available :: chặn đăng nhập khi không gắn được container = **PreventLoginWithFailure**
- Local profiles must NOT be created :: không cho profile cục bộ/tạm

## Q179
- app attach :: image app attach phải trên **SMB file share** (Azure Files, file server), không trên blob container
- To which locations :: so loại lưu trữ trong bảng: share vs container

## Q180
- new Microsoft Teams app :: Teams mới trên AVD cần **WebRTC Redirector Service** và **Visual C++ Redistributable** trên session host

## Q181
- connection target sub-resource :: connection → **host pool**
- feed target sub-resource :: feed → **workspace**
- global target sub-resource :: global → một workspace dùng chung (workspace)

## Q182
- persistent between the session hosts :: profile đi theo người dùng giữa các host = FSLogix
- 200 external users :: người dùng ngoài trả **per-user access pricing**; nội bộ đã có M365 E5
- GPU resources :: NV-series có GPU

## Q183
- processed on the client devices :: offload media Teams về client → **WebRTC Redirector Service** trên session host
- Hardware encoding :: registry **UseHardwareEncoding = 1**

## Q184
- connects to App1 :: muốn dùng được App1 thì user phải được **gán vào AppGrp1**
- Microsoft OneDrive launches :: khóa Run của OneDrive đặt trên **session host** (nơi RemoteApp chạy)

## Q185
- application requirements for App1 :: case yêu cầu độ phân giải cố định → **Display settings** trong RDP Properties

## Q186
- application requirements :: case muốn OneDrive chạy cùng RemoteApp → cài OneDrive và đặt registry trên **session host**

## Q187
- user profile requirements :: case dùng Entra Domain Services → join storage1 vào **managed domain**, không phải AD DS

## Q188
- fslogix.admx :: file .admx → `C:\Windows\PolicyDefinitions`
- English (United States) :: file ngôn ngữ .adml → thư mục con `PolicyDefinitions\en-US`

## Q189
- assign User1 :: user gán được vào **application group** và vào **session host của personal pool**; không gán vào host pool hay host pooled

## Q190
- Distribute new user sessions across all running session hosts :: chia đều = **breadth-first**
- Automatically start a new session host :: scaling tool cũ chạy runbook trong **Azure Automation**

## Q191
- Service updates will be applied :: đọc mục validation environment trong exhibit
- New user connections will be :: đọc trạng thái nhận phiên mới (drain mode / Allow new sessions) trong exhibit

## Q192
- authorize the runbooks :: runbook xác thực tới Azure bằng **managed identity** của Automation account
- minimize administrative effort :: managed identity không cần quản lý chứng chỉ như Run As (đã ngừng)

## Q193
- user session ID :: counter RemoteFX tách theo session ID; lấy ID bằng **qwinsta**

## Q194
- Azure Backup :: Recovery Services vault backup được **Azure VM** và **Azure file share**, không backup image

## Q195
- snapshots :: ANF backup bằng **snapshot policy**: đăng ký tính năng → tạo policy → gán vào volume
- hosted in Azure NetApp Files volumes :: account và volume đã có sẵn

## Q196
- sign out users from the session hosts :: AVD (ARM) dùng **Remove-AzWvdUserSession**; `Invoke-Rds...` là bản Classic

## Q197
- Start/Stop VMs during off-hours :: giải pháp v1 cấu hình bằng **Automation variable**
- never be stopped :: biến loại trừ VM (External_ExcludeVMNames)

## Q198
- fail over to the US West Azure region :: failover VM bằng **Azure Site Recovery**
- What should you do first :: bước đầu của ASR: tạo **Recovery Services vault**

## Q199
- without disconnecting active user sessions :: chặn phiên mới nhưng giữ phiên cũ = **drain mode**
- Drain mode :: đúng tính năng → Yes

## Q200
- without disconnecting active user sessions :: chặn phiên mới nhưng giữ phiên cũ = drain mode
- just-in-time (JIT) VM access :: JIT chỉ mở cổng quản trị, không ảnh hưởng broker → No

## Q201
- without disconnecting active user sessions :: chặn phiên mới nhưng giữ phiên cũ = drain mode
- remove Host1 from the session host list :: xóa host làm mất đăng ký → No

## Q202
- based on the CPU utilization :: cần số liệu CPU từ trong VM → **Diagnostic settings** (guest diagnostics)

## Q203
- single icon :: hai pool cùng một workspace/app → người dùng chỉ thấy một icon
- initiated manually :: active-passive, admin tự chuyển
- Failover times must be minimized :: pool dự phòng đã sẵn sàng → **tạo thêm host pool ở West US**

## Q204
- Azure Virtual Desktop Insights :: Insights đọc dữ liệu từ **Log Analytics workspace**

## Q205
- No validation environment enabled :: validation pool nhận cập nhật dịch vụ **sớm**, kể cả tính năng preview

## Q206
- French language pack was removed :: Windows tự gỡ language pack không dùng
- always available :: Group Policy **tắt cleanup of unused language packs**

## Q207
- Windows activation :: kích hoạt Windows trên Azure = Azure **KMS** (`kms.core.windows.net`), cổng **1688**

## Q208
- Microsoft EndPoint Manager :: Intune chỉ quản lý máy đã enroll
- domain-joined to: On-premises contoso.com domain :: máy AD on-prem muốn enroll Intune phải là **hybrid Azure AD-joined**

## Q209
- Azure Backup to Vault1 :: Recovery Services vault backup được **VM** và **file share**, không backup image

## Q210
- without disconnecting active user sessions :: chặn phiên mới nhưng giữ phiên cũ = drain mode
- Auto-shutdown :: tắt VM làm mất mọi phiên đang chạy → No

## Q211
- a datacenter in the East US region fails :: sự cố **một datacenter** (zone), không phải cả region → availability zones, ZRS
- Costs must be minimized :: không cần replicate sang region khác (GRS/ASR)

## Q212
- users can restore files :: người dùng tự khôi phục từ Previous Versions = **snapshot** của volume NetApp

## Q213
- RDP Shortpath :: Shortpath cần bật trên host, có đường mạng trực tiếp và client hỗ trợ; **web client không dùng Shortpath**

## Q214
- West US :: hai VNet ở hai region
- routed via the Microsoft backbone network :: VNet nối nhau qua backbone = **(global) VNet peering**

## Q215
- minimize costs and administrative effort :: không dựng thêm pool chạy sẵn; replicate VM bằng **Azure Site Recovery**
- disaster recovery environment :: DR cho session host (personal) → ASR recovery plan

## Q216
- Update Management :: Update Management cần **Log Analytics workspace** + **Automation account**

## Q217
- copying files between an Azure Virtual Desktop session and the computers :: tắt drive/clipboard redirection trong **RDP Properties**
- minimize administrative effort :: sửa một chỗ trên host pool, áp dụng cho mọi kết nối

## Q218
- back up the session host data disks :: backup riêng đĩa = **Azure Disk Backup** dùng **Backup vault** (không phải Recovery Services)

## Q219
- Remote Desktop client :: client Windows hỗ trợ Windows 10/11 và Windows 10 IoT Enterprise, không Windows 8.1

## Q220
- secure boot and vTPM :: Secure Boot + vTPM = Security type **Trusted launch**

## Q221
- HostPool1 is a :: đọc số phiên trong exhibit: một host đầy, các host khác 0 → pooled **depth-first**

## Q222
- FSLogix profile containers :: file share backup vào **Recovery Services vault** cùng region
- data disks :: Disk Backup vào **Backup vault** cùng region

## Q223
- dynamically allocate resources :: bật/tắt host theo số phiên = **scaling plan**

## Q224
- Image1 must replicate to the South India region :: Compute Gallery có sẵn replication theo region
- Changes to Image1 must be available :: không copy image; chỉ thêm target region trong SIG1

## Q225
- only approved virtual machine extensions :: policy built-in "Only approved VM extensions" của **Azure Policy**
- minimize administrative effort :: một policy cho mọi VM

## Q226
- technical requirements :: case yêu cầu VM Pool1 chỉ chạy giờ hành chính → runbook **Azure Automation** bật/tắt theo lịch

## Q227
- if a single region fails :: profile phải nằm ở hai region cùng lúc
- Administrative effort must be minimized :: FSLogix **Cloud Cache** ghi đồng thời hai nơi, không cần failover

## Q228
- support the FSLogix profile containers :: chỉ tài khoản có **Azure Files** (SMB) mới dùng được
- highest to lowest redundancy :: thứ tự dự phòng: GRS > ZRS > LRS

## Q229
- can be backed up to :: vault phải **cùng region** và đúng loại: file share/VM → Recovery Services vault

## Q230
- start automatically as user demand increases :: theo nhu cầu = **scaling plan**, không phải Start VM on Connect
- permission to turn on session host virtual machines :: role **Power On Off Contributor** cho service principal AVD

## Q231
- Start VM On Connect :: role **Desktop Virtualization Power On Contributor** cho service principal AVD

## Q232
- Quality of Service (QoS) :: QoS (DSCP) chỉ có tác dụng với luồng **UDP** trực tiếp → bật **RDP Shortpath**

## Q233
- poor frame quality :: chất lượng khung hình = counter **RemoteFX Graphics**

## Q234
- maintenance windows :: scheduled agent updates cho tối đa **2** cửa sổ bảo trì
- retries :: thử lại tối đa **4** lần

## Q235
- back up all the session hosts :: backup VM chỉ có ở **Recovery Services vault**; VM Trusted launch bắt buộc **Enhanced** policy

## Q236
- without disconnecting active user sessions :: chặn phiên mới nhưng giữ phiên cũ = drain mode
- add lock :: resource lock chỉ chặn xóa/sửa tài nguyên → No

## Q237
- pooled host pool :: scaling plan phải **cùng loại** host pool
- East US :: và **cùng region**

## Q238
- network throughput :: băng thông mạng tối đa của VM do **kích thước VM** quyết định

## Q239
- Expedited Forwarding (EF) :: EF = DSCP **46**
- Remote Desktop Services (RDS) traffic :: dịch vụ RDS chạy trong **svchost.exe**

## Q240
- Which resources can you back up to each vault :: **Backup vault** → Azure Disk; **Recovery Services vault** → VM và Azure Files; host pool không backup được

## Q241
- security requirements :: case yêu cầu ghi lại phiên bản client và OS khi kết nối → dữ liệu WVDConnections trong **AVD Insights**

## Q242
- Azure Virtual Desktop Insights :: Insights cần **Log Analytics workspace** và **Azure Monitor Agent** trên session host

## Q243
- as often as possible :: file share backup tối đa mỗi **4 giờ**; VM theo đáp án gốc tần suất khác (Enhanced policy)

## Q244
- how many times :: đếm số kết nối riêng biệt → `dcount(CorrelationId)` trên bảng **WVDConnections**
- per day :: nhóm theo ngày: `bin(TimeGenerated, 1d)`

## Q245
- evaluate the RDS deployment :: đánh giá RDS cũ trước khi chuyển = **Azure Migrate + Lakeside**
- technical requirements :: thứ tự: project Azure Migrate → đăng ký Lakeside → cài agent trên máy RDS

## Q246
- 15 concurrent users :: nhiều phiên đồng thời → Windows Server hoặc Windows Enterprise **multi-session**
- operating system version :: đọc security type trong bảng: Trusted launch chỉ chạy **Gen 2**

## Q247
- Server1 via the Microsoft backbone network :: VM ở VNet khác → **VNet peering**
- storage1 via the Microsoft backbone network :: PaaS ở region khác → **private endpoint** (service endpoint chỉ cùng region)

## Q248
- source for the version of the image definition :: nguồn phải **cùng region** với image definition, không phụ thuộc region của gallery

## Q249
- hybrid-joined session hosts :: máy join domain → dùng **Group Policy**
- roaming user profiles :: đặt đường dẫn roaming cho mọi user trên máy → **Computer Configuration**
- Folder Redirection :: Folder Redirection là thiết lập **User Configuration**

## Q250
- Windows license is assigned to Host1 :: license là thuộc tính của VM, xem trong **Properties của Host1** trên portal

## Q251
- unique computer names and identifiers :: image phải **generalized**
- The custom image must be stored in Gallery1 :: Capture từ Template1 lưu thẳng vào gallery

## Q252
- partner company :: người dùng ngoài trả **per-user access pricing**
- pricing is associated :: cộng thêm chi phí hạ tầng: compute, storage, networking

## Q253
- SH2 must use image version 0.0.1 :: chọn đúng version khi tạo VM, không cần đổi "Exclude from latest"
- Administrative effort must be minimized :: tạo VM rồi thêm vào Pool1

## Q254
- All the session hosts must contain both apps :: app cài sẵn trên mọi host
- full desktop session :: không dùng RemoteApp
- see only their assigned app :: ẩn app theo nhóm user = **FSLogix application masking**

## Q255
- internal and external users :: per-user access cho người ngoài, M365 E5 có sẵn quyền cho người trong
- minimize costs :: một subscription là đủ; nội bộ dùng license rẻ nhất có quyền AVD

## Q256
- Quality of Service (QoS) :: QoS chỉ hiệu quả với UDP trực tiếp
- What should you do first :: triển khai **RDP Shortpath** trước

## Q257
- Azure Image Builder :: trên portal, Image Builder là **Image templates**
- which identity :: Image Builder chạy bằng **user-assigned managed identity**

## Q258
- Azure Files share :: backup Azure Files dùng **Recovery Services vault**
- What should you create first :: share đã có; cần tạo vault

## Q259
- joined to the Active Directory domain :: session host cần đường tới domain controller on-prem
- connectivity between Azure Virtual Desktop and the on-premises network :: VPN S2S: **virtual network gateway** + **local network gateway** + kết nối **Site-to-site (IPsec)**

## Q260
- deploy multiple session hosts :: image dùng cho nhiều VM phải **generalize**
- before you capture the image :: chạy Sysprep trước khi capture; subnet, RG không quan trọng

## Q261
- Microsoft Entra joined session hosts :: máy client không Entra joined cần thuộc tính `targetisaadjoined:i:1`
- minimize administrative effort :: thêm **custom RDP property** một lần trên Pool1

## Q262
- virtual network peering :: peering **không bắc cầu**, và có thể đặt Block traffic ở một chiều
- Windows Defender Firewall :: firewall trong VM đã mở, chỉ còn xét peering

## Q263
- private endpoint connection for Pool :: host pool dùng sub-resource **connection**
- Which two actions :: kèm **re-register Microsoft.DesktopVirtualization** trước lần dùng Private Link đầu tiên

## Q264
- per-user access pricing :: bật ở cấp **subscription**

## Q265
- Azure Resource Manager (ARM) template :: triển khai template = **New-AzResourceGroupDeployment**

## Q266
- Azure VM Image Builder :: provider **Microsoft.VirtualMachineImages**
- What should you do first :: đăng ký resource provider trước

## Q267
- add a private endpoint connection to Pool1 :: Private Link cho AVD
- What should you do first :: **re-register Microsoft.DesktopVirtualization** trên Sub1

## Q268
- Microsoft Entra joined :: đăng nhập VM Entra joined cần role đăng nhập VM
- principle of least privilege :: **Virtual Machine User Login** (không phải Administrator Login)

## Q269
- MSIX app attach :: theo đáp án gốc: MSIX app attach (Kerberos tới share) chỉ hỗ trợ **AD DS**

## Q270
- status of Microsoft Defender Antivirus :: cmdlet Defender bắt đầu bằng `Mp`: **Get-MpComputerStatus**

## Q271
- add Server2 to Pool1 :: thêm VM có sẵn: cài **agent** (RDS Infrastructure Agent) và nhập **registration token**

## Q272
- eight-node Storage Spaces Direct cluster :: số node không quyết định; mirror 3 chiều chịu **2** lỗi cùng lúc
- maximum number of nodes that can fail :: theo khả năng chịu lỗi của kiểu resiliency

## Q273
- Microsoft Entra joined :: host Entra joined mount Azure Files bằng **Microsoft Entra Kerberos**
- hybrid Microsoft Entra tenant :: user hybrid có SID AD cho quyền NTFS

## Q274
- Controlled failover and failback tests :: cần môi trường dự phòng để chuyển qua lại có kiểm soát
- Administrative effort and costs must be minimized :: **active-passive**: West US chuẩn bị sẵn nhưng không chạy song song

## Q275
- Windows client license applied :: portal có ô xác nhận license Windows (multi-tenant hosting rights) khi tạo session host
- Administrative effort must be minimized :: tạo bằng **Azure portal**, không cần script

## Q276
- FSLogix Profile Containers and Office Containers :: cần **Azure Files** (SMB)
- East US :: so loại tài khoản và region trong bảng

## Q277
- join contoso.com :: VM phải phân giải tên domain
- What should you configure first :: trỏ **DNS servers của VNet01** về DNS của AD

## Q278
- add Host3 :: thêm VM có sẵn cần cài agent với registration key
- What should you do first :: **Generate registration key**

## Q279
- Max session limit: 5 :: host chỉ đầy khi đủ 5 phiên
- Start VM on connect: Yes :: chỉ bật VM tắt khi **mọi host đang chạy đã đầy**
- additional users must connect :: số chỗ còn trống trên host đang chạy + 1

## Q280
- prepare VM1 :: generalize: `sysprep /generalize /shutdown /oobe /mode:vm`
- capture and share VM1 :: Capture vào image definition phù hợp trong gallery

## Q281
- unique host name :: image **Generalized**
- create an image based on Host1 :: chọn **Capture** trên VM

## Q282
- VNet1, VNet2, and VNet3 are peered :: Bastion kết nối được VM trong VNet đã peering
- minimize costs :: chỉ cần **1** Bastion

## Q283
- Microsoft Entra joined :: host Entra joined dùng Entra Kerberos; OS phải hỗ trợ (Windows 10/11 Enterprise bản mới)
- Which host pools :: so OS trong bảng: Windows Server không hỗ trợ

## Q284
- directory-level and file-level permissions :: cấu hình NTFS: mount share bằng **storage account key**
- drive letter F :: `net use F: ... /user:...\storage1 key1`

## Q285
- can be changed before deployment :: thuộc tính của host pool (load balancing) vẫn sửa được sau
- external access from the internet :: đọc exhibit: không có public IP → cần cấu hình mạng/Bastion

## Q286
- Dynamically expanding :: Azure chỉ nhận đĩa **fixed size**
- VHDX :: Azure chỉ nhận định dạng **VHD**

## Q287
- User1 will connect to Host1 :: so OS trong bảng: Windows Enterprise multi-session → **Microsoft 365 E5**
- User2 will connect to Host2 :: host Windows Server → **RDS CAL**
- internal users :: per-user access pricing chỉ dành cho người dùng ngoài

## Q288
- Microsoft Entra Domain Services domain :: bật identity source **Entra Domain Services** cho Azure Files
- FSLogix profile containers :: rồi gán **SMB Share Contributor** + NTFS, cấu hình VHDLocations

## Q289
- Microsoft Entra joined :: client không Entra joined (Linux) cần `targetisaadjoined:i:1`
- devices that run Linux :: Linux không join Entra được

## Q290
- load-balancing algorithm :: chỉ host pool **Pooled** có load balancing; personal dùng assignment

## Q291
- runs Windows Server :: Windows Server đa phiên cần role **Remote Desktop Session Host**
- Azure Virtual Desktop agent :: agent cần **registration key**

## Q292
- OneDrive from a RemoteApp :: cài OneDrive và đặt registry Run trên **session host**, không trên máy client

## Q293
- Admin1 can assign Scaling1 to Pool1 :: người cần quyền là **Admin1**, không phải service principal
- Azure Virtual Desktop service principal the Owner role :: gán cho service principal không đổi quyền của Admin1 → No

## Q294
- Admin1 can assign Scaling1 to Pool1 :: Admin1 cần quyền ghi lên host pool và scaling plan
- Admin1 the Owner role :: Owner có mọi quyền → Yes

## Q295
- Admin1 can assign Scaling1 to Pool1 :: Admin1 cần quyền ghi lên host pool và scaling plan
- User Access Administrator :: role này chỉ quản lý quyền truy cập, không ghi tài nguyên → No

## Q296
- joined to Active Directory :: cần Azure Files có AD DS auth
- FSLogix profile containers :: chỉ tài khoản có **Azure Files** (Standard GPv2, Premium file shares); không blob

## Q297
- Admin1 can assign Scaling1 to Pool1 :: người cần quyền là **Admin1**, không phải service principal
- service principal the User Access Administrator role :: không đổi quyền của Admin1 → No

## Q298
- Bicep file :: build Bicep → tạo resource group → `az deployment group create`

## Q299
- Start VM on Connect :: là thuộc tính của **host pool**, không bật trên từng VM hay workspace

## Q300
- Microsoft Entra joined :: client không Entra joined (macOS) vào host Entra joined cần `targetisaadjoined:i:1`
- macOS devices :: máy Mac không join Entra, không dùng SSO ở đây

## Q301
- custom image template :: image template chạy trên VM Image Builder, cần **user-assigned managed identity**
- What should you create first :: tạo identity (và gán quyền) trước khi tạo template

## Q302
- time zone redirection enabled and Storage Sense disabled :: là các script có sẵn trong **custom image template** của AVD
- minimize administrative effort :: thứ tự: gallery → image definition → image template → build

## Q303
- Multiple monitors :: theo đáp án gốc: **Remote Desktop app**
- Camera redirection :: theo đáp án gốc: **Remote Desktop Connection**

## Q304
- Microsoft backbone network :: truy cập storage qua đường riêng: private endpoint hoặc service endpoint
- private endpoint :: IP private trong VNet1 → Yes

## Q305
- Microsoft backbone network :: truy cập storage qua đường riêng: private endpoint hoặc service endpoint
- routing table :: route table chỉ đổi next hop, vẫn tới endpoint public → No

## Q306
- Microsoft backbone network :: truy cập storage qua đường riêng: private endpoint hoặc service endpoint
- network peering :: peering nối hai VNet, storage không nằm trong VNet → No

## Q307
- Microsoft 365 E5 :: E5 có Defender for Endpoint cho **OS client** (Windows 10/11)
- Microsoft Defender for Endpoint :: Windows Server cần Defender for Servers, không có trong M365 E5

## Q308
- route all outbound traffic via FW1 :: hub-spoke: VNet2 cần route qua firewall ở VNet1
- minimize the impact :: theo đáp án gốc: **Azure Route Server** trong VNet2

## Q309
- maximum number of users that can connect simultaneously :: pooled = số host × max session; personal = 1 người/host; cộng các pool

## Q310
- performance requirements :: case yêu cầu số phiên mỗi host và cách dồn phiên → max session limit + load balancing trong **Properties của host pool**

## Q311
- prepare the disk on VM1 :: case: VM1 có đĩa VHDX dynamic → đổi sang **VHD** và **fixed size**

## Q312
- disaster recovery requirements :: case: chịu được sự cố region → **mỗi region một host pool** + profile **Cloud Cache**

## Q313
- networking requirements :: case: session host truy cập tài nguyên on-prem → **VPN Site-to-Site**

## Q314
- performance requirements :: case: nhiều user chung host → **Pooled**; phiên dồn vào một host tới khi đầy → **Depth-first**

## Q315
- CREATOR OWNER :: CREATOR OWNER Modify trên **Subfolders and files only**
- principle of least privilege :: Users chỉ Modify ở This folder only, mỗi người chỉ ghi thư mục của mình

## Q316
- private access :: mỗi host pool cần một endpoint **connection**
- minimum number of private endpoints :: đếm số host pool trong bảng

## Q317
- Dynamically expanding :: Azure chỉ nhận **fixed-size VHD**
- ImageC.vhdx :: VHDX phải chuyển sang VHD
- deploy new hosts :: đĩa VHD upload vào **Blob Storage** (page blob)

## Q318
- Dynamically expanding :: Azure chỉ nhận đĩa **fixed**
- VHDX :: Azure chỉ nhận định dạng **VHD**
- Generation 2 :: Gen 2 vẫn được hỗ trợ, không đổi

## Q319
- Microsoft backbone network :: truy cập storage qua đường riêng: private endpoint hoặc service endpoint
- service endpoint :: cùng region East US, service endpoint Microsoft.Storage dùng được → Yes

## Q320
- load-balancing algorithm :: chỉ host pool **Pooled** có load balancing; personal dùng assignment

## Q321
- performance requirements :: case: giảm độ trễ xác thực → DC của litware.com trên Azure + **AD site** cho mỗi region

## Q322
- FSLogix profile containers :: chỉ tài khoản có Azure Files dùng được: StorageV2 **Standard**; Premium StorageV2 chỉ có page blob
- Seattle office :: case Contoso: xét các storage account ở region của Seattle

## Q323
- performance requirements :: case: Chennai đang forward DNS qua Boston → Chennai dùng DNS của **ISP** để phân giải Internet

## Q324
- create Pool4 :: tạo host pool cần **Desktop Virtualization Contributor** hoặc **Host Pool Contributor**
- join session hosts to the domain :: join domain là quyền trong AD (Domain Admins/được ủy quyền), không phải role Azure

## Q325
- maximum number of users that can connect to Pool4 :: = số VM × max session limit của Pool4
- five concurrent user sessions :: depth-first dồn phiên vào một host tới khi đầy → chỉ cần 1 host

## Q326
- FSLogix profile containers :: chỉ tài khoản có Azure Files dùng được: StorageV2 **Standard**; Premium StorageV2 chỉ có page blob
- Seattle office :: case Contoso: xét các storage account ở region của Seattle

## Q327
- before you can deploy Pool4 :: session host phải join contoso.com → VNET4 cần **DNS servers** trỏ về DC

## Q328
- security requirements and the performance requirements :: case: cho phép tường minh lưu lượng AVD/M365 → Azure Firewall + Firewall Manager, hoặc NSG + application security groups

## Q329
- deployment requirements :: case: cài sẵn agent vào image khi có thể → **FSLogix agent** (AVD Agent cần token nên không cài sẵn)

## Q330
- deployment requirements :: case: dùng PowerShell tạo token → **New-AzWvdRegistrationInfo**
- run first :: token phải có trước khi thêm VM

## Q331
- technical requirements :: case: Operator2 sửa RDP Properties (thuộc tính host pool) → **Host Pool Contributor**

## Q332
- create Pool4 :: tạo host pool cần **Desktop Virtualization Contributor** hoặc **Host Pool Contributor**
- join session hosts to the domain :: join domain là quyền trong AD, không phải role Azure

## Q333
- performance requirements :: case: giảm độ trễ xác thực → DC của litware.com trên Azure + **AD site** cho mỗi region

## Q334
- user profile requirements :: case: Azure Files với AD DS auth → tạo share, đăng nhập VM1 bằng user domain, cài **AzFilesHybrid**, chạy **Join-AzStorageAccountForAuth**

## Q335
- security requirements :: case: Admin1 quản lý workspace (**Workspace Contributor**) và xem app group (**Application Group Reader**)

## Q336
- authentication requirements :: case: MFA + xác thực lại 8 giờ → cloud app **Azure Virtual Desktop** + **Sign-in frequency**

## Q337
- security requirements :: case: Admin2 quản lý app group (**Application Group Contributor**) và gán cho user (**User Access Administrator**)

## Q338
- device redirection settings :: redirection là RDP Properties của **host pool** (Pool1)

## Q339
- technical requirements :: case: chuyển User Profile Disks sang FSLogix bằng script cần **Hyper-V**, **ActiveDirectory**, **Pester**

## Q340
- user profile requirements :: case: Admin1 chỉ dùng profile cục bộ → **FSLogix Profile Exclude List**

## Q341
- resiliency of the user profiles :: case: replicate **đồng bộ** giữa hai region → **Cloud Cache** (GRS là bất đồng bộ)

## Q342
- technical requirements :: case: VM Pool1 chỉ chạy giờ hành chính → runbook **Azure Automation** bật/tắt theo lịch

## Q343
- confidential virtual machine :: chỉ chọn được **lúc tạo VM**, không chuyển VM có sẵn → tạo VM mới
- session host named VM1 :: bẫy: VM1 đã tồn tại và là VM thường

## Q344
- minimize the number of permissions granted to each session host :: truy cập bằng **danh tính người dùng** thì session host không cần quyền nào
- FSLogix profile containers :: FSLogix mặc định attach bằng user (`AccessNetworkAsComputerObject = 0`)

## Q345
- Microsoft Authenticator app :: bắt **MFA** ở Grant
- web browser :: điều kiện theo loại client → **Client apps** (Browser)

## Q346
- Azure Virtual Desktop service principal :: tính năng mà **AVD tự thao tác** trên tài nguyên: bật tắt VM (autoscale), đọc share (app attach)
- Which two :: chọn đúng hai

## Q347
- MSIX image :: tạo image từ gói MSIX → **msixmgr.exe**
- optimize performance :: **CIM** nhanh hơn VHDX và VHD
- Windows 11 :: CIM hợp nhất với Windows 11

## Q348
- Windows app :: có bản cho Windows, macOS, iOS, Android → mọi loại thiết bị
- Remote Desktop web client :: không hỗ trợ thiết bị di động → chỉ tablet Windows và laptop

## Q349
- can only launch App1 when the user connects to Host1 :: App1 có trên cả hai host → ẩn ở **Host2**
- FSLogix application masking :: rule chạy theo từng máy, file rule đặt trên máy nào có tác dụng ở máy đó

## Q350
- uses the registry and creates files while being installed :: cần công cụ **ghi lại quá trình cài** → MSIX Packaging Tool
- App Attach package :: app attach dùng gói **MSIX**

## Q351
- Microsoft 365 Apps for business :: chỉ có Office, không có quyền Windows
- run Windows 11 :: OS client → license Windows Enterprise, không phải RDS CAL
- minimize costs :: chỉ mua phần còn thiếu

## Q352
- assign Host1 as a personal desktop :: sửa **một session host** → `Update-AzWvdSessionHost -AssignedUser`

## Q353
- five concurrent user sessions :: nhiều phiên trên một máy → **multi-session** hoặc Windows Server
- minimize licensing costs :: Windows Server cần thêm RDS CAL → loại

## Q354
- assign users to AG1 :: gán người dùng là gán role → **User Access Administrator**
- sign out disconnected users :: thao tác trên phiên → **User Session Operator**
- least privilege :: không chọn role Contributor rộng hơn

## Q355
- standard storage account :: ổ HDD → chuyển sang **Premium** (SSD)
- reduce how long it takes to sign in :: cần **hiệu năng** storage, không phải đổi cách xác thực
- minimize administrative effort :: dùng dịch vụ PaaS, loại Storage Spaces Direct

## Q356
- active-active :: VM ở cả hai region cùng chạy → loại Site Recovery
- only a single workspace :: dùng chung **một host pool** cho hai region

## Q357
- Quality of Service (QoS) :: QoS chỉ áp dụng cho UDP của RDP Shortpath
- What should you do first :: bật **RDP Shortpath** trước

## Q358
- specific session host each time :: máy cố định → **personal** host pool

## Q359
- Minimize costs :: standard rẻ hơn premium
- Support FSLogix Profile containers :: loại tài khoản không có Azure Files (StorageV2 Premium, BlockBlobStorage)

## Q360
- if a region fails :: cần sao chép sang region khác → **GRS/GZRS**
- minimize administrative effort :: dịch vụ PaaS có sẵn dự phòng → Azure Files

## Q361
- join the session hosts to Pool1 :: đăng ký vào pool cần **registration key** còn hạn
- West Europe :: bẫy: khác region không cần peering
- What should you do first :: tạo key trước khi tạo VM

## Q362
- inactive for 30 minutes :: idle timeout → **Session Time Limits**
- single session host :: một máy nên dùng Local Group Policy

## Q363
- Dynamically expanding :: Azure chỉ nhận **fixed-size VHD**
- ImageC.vhdx :: VHDX phải chuyển sang VHD
- source for the deployment :: upload vào **Blob Storage** (page blob)

## Q364
- redirection of USB drives :: chuyển hướng ổ đĩa → **RDP Properties** của host pool
- all the USB drives are accessible :: `drivestoredirect:s:*`
