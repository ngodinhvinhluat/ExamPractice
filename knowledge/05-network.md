# Mạng cho Azure Virtual Desktop
<!-- refs: netconn fqdn bandwidth latency shortpath fwavd nsg servicetags udr peering dnsvnet privatelink filespe proxy -->

Câu hỏi mạng trong đề AZ-140 xoay quanh một ý nền: **người dùng không kết nối thẳng vào session host**. Cả máy người dùng lẫn session host đều gọi ra dịch vụ AVD của Microsoft, và dịch vụ nối hai bên lại. Hiểu luồng này thì các câu về cổng, firewall, NSG, Private Link hay RDP Shortpath đều suy ra được. Bài đi từ luồng kết nối, đến việc kiểm soát lưu lượng đi ra, mạng nội bộ (DNS, VPN, peering), kết nối riêng tư, rồi hiệu năng và băng thông.

## 1. Luồng kết nối: reverse connect

Với RDP truyền thống, người dùng mở cổng 3389 trên máy chủ rồi kết nối vào. AVD làm ngược lại, gọi là **reverse connect**:

1. Trên session host, **AVD Agent chủ động kết nối ra ngoài** tới dịch vụ AVD (qua HTTPS 443) và giữ kết nối đó.
2. Người dùng mở client, đăng nhập, client cũng **gọi ra** dịch vụ AVD (gateway).
3. Dịch vụ AVD ghép hai kết nối lại với nhau.

![Cả client và session host đều gọi ra ngoài, không ai gọi vào host. Shortpath chỉ thay đường dữ liệu RDP sang UDP.](diagrams/reverse-connect.svg)

Từ luồng này suy ra ba điều đề hay hỏi:

- Session host **không cần cổng inbound** và không cần public IP.
- Lưu lượng từ máy người dùng tới AVD đi **qua Internet tới địa chỉ public của Microsoft**, không đi qua VPN site-to-site của công ty. Muốn ưu tiên băng thông cho AVD (QoS) thì phải ưu tiên lưu lượng HTTPS tới Azure/Microsoft 365 (Q7).
- Vì người dùng không đi vào VNet, **NSG hay firewall trong VNet không lọc được người dùng theo vị trí**. Muốn chỉ cho phép đăng nhập từ văn phòng hay quốc gia nhất định thì dùng **Conditional Access với named locations** (Q108, Q142).

<!-- quiz -->
? Session host AVD cần mở cổng inbound nào từ Internet?
+ Không cần cổng inbound nào
- TCP 3389
- TCP 443
= Reverse connect: agent trên host chủ động kết nối ra ngoài.
? Chỉ cho phép kết nối AVD từ văn phòng. Dùng gì?
- NSG trên subnet session host
+ Conditional Access với named locations
- Azure Firewall
= Người dùng kết nối tới IP public của Microsoft, không đi vào VNet, nên NSG/Firewall không lọc được theo vị trí (Q108).
<!-- /quiz -->

## 2. Kiểm soát lưu lượng đi ra (outbound)

Session host vẫn cần đi ra Internet tới các endpoint của AVD, Azure và Microsoft 365. Nhiều công ty muốn chặn mọi thứ khác. Có ba công cụ, thường dùng kết hợp:

- **NSG với service tag**: cho phép đi ra tới các service tag bắt buộc (WindowsVirtualDesktop, AzureCloud, AzureMonitor…), rồi thêm rule Deny Internet (Q35). NSG chỉ lọc theo IP và service tag, không lọc theo tên miền.
- **Azure Firewall với FQDN tag**: lọc theo tên miền nhờ FQDN tag *WindowsVirtualDesktop* và *Office365*, quản lý tập trung bằng Firewall Manager. Nếu network rule dùng tên miền (FQDN) thì firewall phải bật **DNS Proxy** để tự phân giải tên.
- **UDR 0.0.0.0/0 trỏ về firewall**: ép mọi lưu lượng đi ra phải qua firewall, thường dùng trong mô hình hub-spoke.

![Mô hình hub-spoke: UDR ép lưu lượng ra Internet qua firewall, còn lưu lượng tới Azure Files đi private endpoint.](diagrams/outbound.svg)

Các thứ **không** lọc được lưu lượng, hay bị đưa ra làm bẫy: RDP Properties, address space của VNet, IP configuration của NIC (Q26, Q36, Q37).

Endpoint đáng nhớ: **`azkms.core.windows.net:1688`** dùng để kích hoạt Windows (Q207).

**Hai đề hay gặp về outbound:**
- Cho phép tường minh lưu lượng tới Microsoft 365 và AVD ở **nhiều region** với ít công quản trị: hoặc đặt **một Azure Firewall mỗi region** và quản lý chung bằng **Firewall Manager** với FQDN tag, hoặc dùng **NSG + application security group** với service tag. Mỗi cách là một giải pháp hoàn chỉnh (Q328).
- Hub-spoke, firewall ở hub, AVD ở spoke: cách thường làm là UDR 0.0.0.0/0 về IP private của firewall trên subnet AVD. Đáp án gốc của đề lại chọn **Azure Route Server** đặt trong VNet spoke, để quảng bá default route qua BGP thay vì sửa UDR từng subnet (Q308).

<!-- quiz -->
? Azure Firewall có network rule dùng FQDN thì cần bật gì?
+ DNS Proxy
- Threat intelligence
- Forced tunneling
= Network rule dùng FQDN cần firewall làm DNS Proxy để phân giải tên.
<!-- /quiz -->

## 3. DNS và kết nối về mạng công ty

Session host thường phải **join domain**, nên chúng phải tìm được domain controller. Việc này phụ thuộc vào DNS:

- Đặt **DNS servers ở cấp VNet** trỏ về các DC, nên khai báo 2 DC để dự phòng, DC nằm trong Azure đặt trước (Q14, Q277, Q327).
- Nếu dùng Entra Domain Services: sau khi tạo managed domain, đổi DNS của VNet về 2 địa chỉ IP của managed domain (Q2).

Nếu DC hay ứng dụng nằm ở văn phòng, VNet cần đường nối về mạng công ty. Cách phổ biến là **VPN site-to-site**, gồm ba thành phần:
- **VPN gateway** đặt trong một subnet có tên bắt buộc là **GatewaySubnet**.
- **Local network gateway** mô tả phía văn phòng (IP public và các dải mạng của văn phòng).
- Một **connection** kiểu Site-to-site (IPsec) nối hai bên (Q259).

Khi văn phòng thêm dải mạng mới, sửa **address space của local network gateway** (Q60). Đề nói "session host phải truy cập tài nguyên on-premises" thì chọn **VPN site-to-site** (hoặc ExpressRoute). VPN **point-to-site** dành cho từng máy client, on-premises data gateway dành cho Power BI/Logic Apps, còn networking settings của host pool chỉ bật tắt truy cập public/private tới AVD (Q313). Nếu các subnet hiện có đã chiếm hết address space của VNet thì phải **thêm address space cho VNet** trước rồi mới tạo được GatewaySubnet (Q52).

<!-- quiz -->
? Session host không join được domain vì không phân giải được tên domain. Sửa ở đâu?
+ DNS servers ở cấp VNet trỏ về DC
- DNS của NIC trỏ về 8.8.8.8
- Thêm private DNS zone `privatelink.file.core.windows.net`
= Host join domain phải dùng DNS của AD (Q14).
<!-- /quiz -->

## 4. Nối các mạng Azure với nhau và tới dịch vụ PaaS

Có ba công cụ, mỗi cái giải một bài toán khác nhau:

- **VNet peering** nối hai VNet để máy ở hai bên nói chuyện qua mạng backbone của Azure. Hai VNet ở hai region khác nhau thì gọi là global peering (Q214). Peering **không bắc cầu**: VNet1 nối VNet2, VNet2 nối VNet3 thì VNet1 vẫn chưa tới được VNet3. Muốn đi được phải peering trực tiếp, hoặc dùng NVA/gateway kèm UDR (Q262).
- **Private endpoint** đưa một dịch vụ như Storage/Azure Files vào VNet bằng một **IP private**. Session host truy cập share qua IP này, kể cả từ region khác. Cần thêm private DNS zone `privatelink.file.core.windows.net` để tên miền trỏ về IP private.
- **Service endpoint** (Microsoft.Storage) không tạo IP private mà cho subnet đi tới dịch vụ cùng region qua đường backbone tối ưu, và cho phép storage chỉ nhận lưu lượng từ subnet đó (Q319).

| Nhu cầu | Giải pháp |
|---|---|
| Máy ở VNet/region khác nói chuyện qua backbone | **VNet peering** |
| Truy cập Azure Files qua IP private, kể cả khác region | **Private endpoint** + private DNS zone |
| Truy cập Storage cùng region, đường tối ưu | **Service endpoint** |
| VNet1 → VNet2 → VNet3 | Peering không bắc cầu: cần NVA/gateway + UDR |

**Đề dạng "giải pháp này có đạt không" cho Azure Files qua đường riêng.** Storage account không nằm trong VNet nào, nên chỉ hai thứ làm lưu lượng tới storage đi đường riêng: **private endpoint** (Q304) hoặc **service endpoint**. **Route table (UDR)** chỉ đổi next hop, lưu lượng vẫn tới endpoint public (Q305). **Peering** chỉ nối hai VNet với nhau, không liên quan tới storage (Q306). Khi storage nằm **khác region** với host pool thì chọn private endpoint, vì service endpoint chỉ hiệu quả trong cùng region. Còn máy ở VNet khác region thì nối bằng global peering (Q247).

<!-- quiz -->
? VNet1 peering VNet2, VNet2 peering VNet3. VM trong VNet1 có tới VNet3 được không?
- Được, peering tự bắc cầu
+ Không, cần peering trực tiếp hoặc NVA/gateway kèm UDR
- Được, nếu cả ba VNet cùng region
= Peering không bắc cầu (Q262).
<!-- /quiz -->

## 5. Private Link cho chính AVD

Mục trước nói về đưa *storage* vào mạng riêng. **Private Link cho AVD** đưa luôn *lưu lượng tới dịch vụ AVD* vào mạng riêng, để client và session host không phải đi qua Internet công cộng. Mỗi private endpoint gắn với một loại tài nguyên AVD, gọi là sub-resource:

| Sub-resource | Gắn vào | Dùng cho |
|---|---|---|
| **connection** | **Host pool** | Lưu lượng RDP và agent |
| **feed** | **Workspace** | Tải danh sách desktop và app |
| **global** | Một workspace (nên tạo workspace riêng làm placeholder) | Khám phá feed lần đầu, mỗi deployment một cái |

Trước khi dùng phải **re-register resource provider Microsoft.DesktopVirtualization** (Q263, Q267). Session host và application group **không** có private endpoint riêng (Q181). Số endpoint tối thiểu cho lưu lượng RDP là **mỗi host pool một endpoint connection** (Q316).

<!-- quiz -->
? Private Link cho AVD: sub-resource *connection* gắn vào đâu?
+ Host pool
- Workspace
- Storage account
= *connection* gắn vào host pool, *feed* gắn vào workspace, *global* gắn vào một workspace placeholder.
? Trước khi dùng Private Link cho AVD phải làm gì?
+ Re-register resource provider Microsoft.DesktopVirtualization
- Tạo Azure Firewall
- Tắt RDP Shortpath
= Đây là bước đầu tiên (Q263, Q267).
<!-- /quiz -->

## 6. RDP Shortpath và QoS

Mặc định, dữ liệu RDP đi qua gateway của AVD bằng TCP. **RDP Shortpath** cho phép dữ liệu đi **trực tiếp bằng UDP** giữa client và session host, nên độ trễ thấp và ổn định hơn. Có hai kiểu:

- **Shortpath cho managed networks**: client có đường riêng tới session host (VPN hoặc ExpressRoute). Session host lắng nghe **UDP 3390**. Trên firewall của host, cho phép chương trình **svchost.exe** (dịch vụ TermService) (Q155).
- **Shortpath cho public networks**: client và host tìm đường tới nhau qua Internet bằng STUN/TURN.

**Web client không hỗ trợ Shortpath** (Q213).

Khi đã có đường UDP riêng, có thể bật **QoS** để mạng công ty ưu tiên lưu lượng này. Vì QoS đánh dấu gói UDP, nó **cần RDP Shortpath trước** (Q232, Q256, Q357). Giá trị DSCP dùng là **46 (Expedited Forwarding)**, áp cho **svchost.exe** (Q239).

<!-- quiz -->
? Người dùng dùng web client. RDP Shortpath có hoạt động không?
- Có, với public networks
+ Không, web client không hỗ trợ Shortpath
- Có, nếu bật QoS
= Web client không hỗ trợ RDP Shortpath (Q213).
? Muốn bật QoS cho lưu lượng RDP. Điều kiện cần có trước?
+ RDP Shortpath
- Private Link
- Azure Bastion
= QoS (DSCP 46) áp dụng cho lưu lượng UDP của Shortpath (Q232, Q256).
<!-- /quiz -->

## 7. Ước lượng băng thông và chọn region

Để tính băng thông cho đường truyền của văn phòng, nhân số người dùng của mỗi loại workload với băng thông tham khảo mỗi phiên:

| Workload (số liệu dùng trong đề) | Băng thông mỗi phiên |
|---|---|
| Light | 1,5 Mbps |
| Medium | 3 Mbps |
| Heavy | 5 Mbps |
| Power | 15 Mbps |

Chỉ tính những người **thật sự đi qua đường truyền đang xét**. Người làm ở nhà không đi qua VPN văn phòng thì không cộng vào. Ví dụ Q13: 10 người Light, 5 Medium và 5 Heavy đi qua văn phòng → 10 × 1,5 + 5 × 3 + 5 × 5 = **55 Mbps**.

Để chọn region có độ trễ thấp cho người dùng, đề dùng **Azure Virtual Desktop Experience Estimator** (công cụ cũ) (Q9). Nếu văn phòng ở xa đang **forward DNS** về một văn phòng khác thì việc phân giải tên tới endpoint AVD cũng chậm theo. Cách sửa là cho DNS resolver tại chỗ dùng DNS của ISP làm forwarder (Q323). Sau khi triển khai thì theo dõi *Connection quality* trong AVD Insights.

<!-- quiz -->
? Văn phòng có 20 người Light và 10 người Medium đi qua VPN, 5 người Heavy làm ở nhà. Đường VPN cần bao nhiêu băng thông?
- 85 Mbps
+ 60 Mbps
- 45 Mbps
= 20 × 1,5 + 10 × 3 = 60 Mbps. Người làm ở nhà không đi qua VPN nên không tính.
<!-- /quiz -->

## 8. Quản trị viên vào session host

Session host không có public IP và không mở cổng RDP, vậy admin vào máy bằng cách nào?

- **Azure Bastion**: admin RDP vào máy ngay trên portal, máy không cần public IP (Q105, Q130). Một Bastion phục vụ được cả các VNet đã peering (Q282). Muốn dùng mstsc hoặc `az network bastion rdp` từ máy mình thì cần Bastion **Standard SKU** và bật **Native client support** (Q82, Q169).
- **JIT VM access**: mở cổng quản trị trong thời gian ngắn khi có yêu cầu. Tính năng này thuộc **Defender for Servers Plan 2** và cần có **NSG** (trên NIC hoặc subnet) để mở/đóng rule (Q80, Q89).

<!-- quiz -->
? Admin muốn RDP vào session host bằng mstsc qua Azure Bastion. Cần gì?
- Bastion Basic SKU
+ Bastion Standard SKU bật Native client support
- Public IP cho session host
= Native client (mstsc, `az network bastion rdp`) cần Standard SKU (Q82, Q169).
<!-- /quiz -->

## Luyện tập từ đề

Các câu dưới đây được rút gọn từ câu thật trong đề, giữ nguyên tình huống và các lựa chọn chính. Mỗi câu ghi số câu gốc: làm xong, bấm vào số đó để mở câu đầy đủ khi cần xem lại bảng hay hình.

<!-- quiz: de -->
? Văn phòng 40 người: 20 Light (1,5 Mbps), 10 Medium (3 Mbps), 10 Heavy (5 Mbps). Một nửa làm ở nhà, không dùng VPN. Băng thông văn phòng → Azure cần khoảng bao nhiêu?
@ 13
+ 55 Mbps
- 110 Mbps
- 30 Mbps
- 220 Mbps
= Người ở nhà đi thẳng Internet, không tốn băng thông văn phòng. Chỉ tính một nửa: 15 + 15 + 25 = 55 Mbps.
? Chặn người dùng ra Internet từ phiên AVD nhưng host vẫn tới được dịch vụ Microsoft. Giải pháp "rule trong NSG của subnet session host" có đạt không?
@ 35
+ Có
- Không
= Cho phép các service tag cần cho AVD (WindowsVirtualDesktop, AzureCloud…) rồi **Deny** tag Internet với priority thấp hơn.
? VNet1 10.10.0.0/16, Subnet1 cũng 10.10.0.0/16 chứa 10 host. Muốn thêm VPN gateway. Làm gì trước?
@ 52
- Tạo GatewaySubnet ngay trong VNet1
+ Thêm một dải mới vào address space của VNet1
- Thu nhỏ Subnet1
- Tạo local network gateway
= Subnet1 chiếm hết address space nên không còn chỗ cho **GatewaySubnet**. Phải mở rộng address space trước.
? Private endpoint sub-resource *feed* gắn vào tài nguyên nào?
@ 181
- Host pool
+ Workspace
- Application group
- Session host
= connection → host pool; feed → workspace; global → một workspace (nên dùng workspace placeholder riêng).
? HostPool1 (East US) cần tới Server1 (West US) hoàn toàn qua backbone Microsoft. Dùng gì?
@ 214
+ Virtual network peering
- Service endpoint
- Route table
- Traffic Manager
= Global VNet peering đi trên backbone bằng IP private. Service endpoint chỉ cho dịch vụ PaaS.
? Pool2 (VNet2, West US) cần tới storage1 (East US) qua backbone Microsoft. Cấu hình gì trên VNet2?
@ 247
- Service endpoint Microsoft.Storage
+ Private endpoint cho storage1
- VNet peering
= Private endpoint hoạt động khác region qua IP private. Service endpoint của Storage chỉ hiệu quả trong cùng region.
? VNet1 ↔ VNet2 peering, VNet2 ↔ VNet3 peering, không có NVA hay UDR. Host1 (VNet1) có tới Host3 (VNet3) được không?
@ 262
- Có, nhờ Allow forwarded traffic
+ Không, peering không bắc cầu
= Peering **không transitive**. Allow forwarded traffic chỉ có tác dụng khi có NVA/gateway và UDR.
? Session host mới trong VNet01 phải join contoso.com (AD DS on-prem qua VPN). Cấu hình gì trước?
@ 277
+ DNS servers của VNet01 trỏ tới DNS của AD
- RDP Properties của host pool
- Thêm subnet mới
- Cấu hình lại VPN
= Join domain cần tìm được DC qua DNS. Đặt DNS ở cấp VNet là ít công nhất (giống Q2 với Azure AD DS).
<!-- /quiz -->
