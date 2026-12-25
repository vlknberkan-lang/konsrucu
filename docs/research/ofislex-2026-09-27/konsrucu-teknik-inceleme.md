# Konsrücü: ürün ve teknik fizibilite incelemesi

Tarih: 27 Eylül 2026. Kapsam: yerel kaynak kodun seçici, salt okunur incelemesi. Bu rapor için uygulama kodu değiştirilmedi; test, build, üretim sorgusu, gerçek evrak okuma, UYAP işlemi veya dış iletişim yapılmadı. Dosya referansları bu çalışma kopyasındaki satırlardır. Ortam değişkenleri ve gizli değerler okunmadı.

## Karar özeti

Konsrücü, sıfırdan kurulacak bir hukuk yazılımı değildir: rücu/icra odaklı kapsamlı bir operasyon çekirdeği, UYAP eklentisi, belge işleme, avukat onaylı süre ve dava akışları, kaynaklı dilekçe üretimi, ticari plan ve kredi altyapısı kaynak kodda mevcuttur. **En gerçekçi ilk ticari ürün, sigorta rücu dosyaları yöneten bürolar için güvenilir bir operasyon ve belge çalışma alanıdır.** Genel amaçlı bir hukuk bürosunun bütün işlerini kapsama hedefi ayrı ve daha büyük bir programdır.

Başlıca eksik ekran sayısı değildir. Ürünleşmenin kritik yolu; büro ile müvekkili ayıran veri modeli, tüm işlemlerde tutarlı yetki, dış büronun kendi kendine kurulabilmesi, UYAP/evrak bütünlüğü, gerçek kullanımda doğruluk ölçümü ve destek maliyetidir. Koddaki yetenek, özelliğin canlı ortamda açık ve kullanıcı tarafından başarıyla kullanıldığı anlamına gelmez.

## Kaynak kodla doğrulanan 20 bulgu

| No | Kanıt | Bulgu ve ticari anlamı |
|---|---|---|
| 1 | `prisma/schema.prisma:2`, `:179`, `:291`, `:311` | Şema tarihsel olarak **Musteri = sigortacı/tenant** kuruyor; Proje tenant altında, RucuDosyasi doğrudan musteriId taşıyor. Mevcut müşteri çalışma şekli için anlamlı; bağımsız bürolara satış için Büro/Organizasyon ile Müvekkil ayrımı gerekli. |
| 2 | `app/kayit/actions.ts:26`, `:50`, `:58`, `:63` | Self-serve kayıt gerçekten yazılmış: Supabase kayıt → ADMIN kullanıcı → Musteri → üyelik → ayarlar. Yeni kayıtta büro adı hem Musteri.ad hem alacakliUnvan yapılıyor. Böylece eski sigortacı tenant ile yeni büro tenant aynı kavramda birleşiyor; yanlış alacaklı künyesi riskini doğuruyor. Ayrıca uygulama kayıtları tek transaction içinde değil; kısmi kayıt oluşursa kurtarma akışı gerekir. |
| 3 | `prisma/schema.prisma:227`, `:231`, `:247` | Rol Kullanici üzerinde global; MusteriKullanici yalnız iki kimlik içeriyor. Aynı kişinin farklı bürolarda farklı yetkisini, daveti, koltuk tahsisini, büro yöneticiliğini ve müşteri portalı rolünü ifade etmiyor. |
| 4 | `lib/konsrucu/db.ts:12`, `:19`; `lib/supabase/middleware.ts:29`; `prisma/sql/b1/001_veri_onarim.sql:111` | Auth için getUser ve üyelikten izinli tenant kontrolü mevcut. SQL açıklaması, uygulamanın RLS'yi aşan rolle bağlandığını; RLS'nin PostgREST erişimini kapattığını açıkça belirtiyor. Bu nedenle uygulama sorgularının tenant filtresi temel güvenlik sınırı. “RLS var, bütün veri ayrımı garanti” denemez. |
| 5 | `app/(app)/ayarlar/actions.ts:13`, `:25`; `app/(app)/sureler/actions.ts:34` | Yetki tutarlılığı eksikliği için somut örnek: ayarlarKaydet üyeliği denetliyor ancak rol/pasiflik kapısı içermiyor; süreler action'ı hem kullanıcı aktifliğini hem rolü hem müşterinin aktifliğini denetliyor. Bu statik gözlemdir; üretimde istismar test edilmedi. Merkezi yetki katmanı ve olumsuz erişim testleri satış öncesi öncelikli. |
| 6 | `app/(app)/akilli-giris/iceri-aktar/actions.ts:90`, `:94`, `:98`; `lib/import/hugo.ts:55` | Excel girişi Hugo/Zurich/Ray takip sütunlarına özel. Zurich biçimi, tenant adında “zurich” aramasıyla kontrol ediliyor. Hatalı şirkete yazımı engelleme niyeti doğru, fakat büro bazlı SaaS için veri kaynağı profili ve müvekkil eşleştirmesine dönüşmeli. |
| 7 | `app/(app)/atanan-dosyalar/actions.ts:39`, `:63`, `:85` | İncelenen “Hugo'dan çekildi” action'ı dosyayı indirmiyor; çekildi bayrağını ve durumunu değiştiriyor. Repoda bu action'ı uçtan uca Hugo indirme entegrasyonu diye sunmak doğru olmaz; varsa ayrı otomasyon ayrıca doğrulanmalı. |
| 8 | `extension/manifest.json:4`; `extension/README.md:41`, `:51`, `:57`; `extension/content.js:18` | Kaynakta UYAP eklenti 2.0.0 var: kişisel anahtar, iş kuyruğu, nabız, dava keşfi, senkron, takip açma kopilotu. Çalışma aktif UYAP oturumuna/sekmesine bağlı; tam bağımsız arka plan servisi değil. Takip gönderimi insan onayı içeriyor. Store'daki sürüm ve üretim uyumu bu incelemede doğrulanmadı. |
| 9 | `extension/content.js:588`; `extension/README.md:134`; `app/api/uyap/takip-hedefler/route.ts:128` | Evrak listeleme isteği pageNumber:1 ile sınırlı; README uzun dosyada eski itiraz/tebliğ evrakının kaçabileceğini belirtiyor. Ayrıca takip hedefleri VKN'li kurum borçluyu v1 için manuel akışa bırakıyor. Ürün kapsamı ve satış vaadi bu sınırları açıkça yansıtmalı. |
| 10 | `lib/konsrucu/uyap-auth.ts:4`, `:32`, `:52`, `:70` | Yeni eklenti anahtarları kişi bazlı ve özetlenmiş; iptal/son kullanım/üyelik denetimi var. Eski tenant anahtarı eski uçlarda hâlâ kabul ediliyor. Geçişin sonlandırılması, anahtar döndürme ve destek prosedürü ölçeklenme işi. |
| 11 | `lib/konsrucu/evrak-metin/pdf.ts:2`, `:8`, `:151`, `:246`; `lib/konsrucu/evrak-metin/index.ts:47` | PDF sayfa bazlı okunuyor; taranmış/hibrit sayfa, okunmayan sayfa ve OCR ihtiyacı açıkça işaretleniyor. DOCX/UDF/XML gibi okuyucular mevcut. Bu, “bütün evraklara otomatik OCR tamam” demek değil; OCR hizmetinin kapsama, hız ve maliyeti ayrıca ölçülmeli. Eski DOC, MSG, EML vb. için dönüşüm isteyen sınırlar var. |
| 12 | `lib/ai/cagri.ts:4`, `:171`, `:215`; `lib/ai/bayrak.ts:4`, `:53`; `lib/konsrucu/dilekce-v2/bayrak.ts:11` | AI merkezi bir maskelenme/sızıntı taraması/geri açma katmanından geçiyor; güçlü bir başlangıç. Ancak AI yüzeyleri ve görsel gönderim bayrakla açılıyor, dilekçe v2 varsayılan kapalı. Canlı bayraklar okunmadığı için aktiflik iddiası yapılamaz. Maskeleme varlığı tek başına hukuki uygunluk veya hatasız gizlilik garantisi değildir. |
| 13 | `app/(app)/dilekceler/uret/actions.ts:80`, `:199`, `:250`, `:280`; `prisma/schema.prisma:1470`, `:1490` | Dilekçe v2 yalnız serbest bir sohbet kutusu değil: dosya kartı, olgu bağı, atıf onayı, kalite kontrolü, sürüm ve avukat metni ayrımı içeriyor. Satılabilir farklılaşma için bu alan umut verici; sahte/kurgusal ve izinli gerçek örneklerle hatalı olgu/atıf oranı ölçülmeli. |
| 14 | `app/(app)/dosya-islem/arabuluculuk-actions.ts:75`, `:211`; `app/(app)/dosya-islem/dava-actions.ts:101`, `:491`, `:569`, `:595` | Arabuluculuk kaydı/son tutanak; dava hazırlığı, karar, kesinleşme, tahsilat onayı ve kapanış akışları kodda uygulanmış. Bu sadece şema taslağı değil, işlem uçları da var. Kapsam hâlâ rücu/icra ağırlıklı; aile, ceza, iş, danışmanlık işlerinin tümüne hazır olduğu çıkarılamaz. |
| 15 | `prisma/schema.prisma:861`, `:896`, `:1169`; `lib/konsrucu/sure/turler.ts:4`, `:8`, `:14`; `vercel.json:3` | Takvim, takip görevi, süre defteri ve zamanlanmış hatırlatma işleri mevcut. Süre kataloğu önerilen günü sistemin hesapladığını, onaylı günü avukatın teyit ettiğini söylüyor. Bazı e-posta tercihleri mevcut büronun talebiyle kodda kapalı; ticari üründe tenant/kullanıcı tercihlerine dönüştürülmeli. “Hiçbir süre kaçmaz” garantisi için kanıt yok. |
| 16 | `prisma/schema.prisma:508`, `:523`, `:819`; `app/(app)/masraf/actions.ts:39`, `:165`; `app/(app)/dosya-islem/dava-actions.ts:595` | Ödeme/dekont, masraf makbuzu, taksit ve tahsilat teyidi var. Bunlar tam büro muhasebesi, banka mutabakatı, avukatlık ücret sözleşmesi, e-SMM/e-fatura ve cari hesap alt defteriyle eş tutulmamalı; incelenen modelde kapsamlı bir genel muhasebe/abonelik tahsilat modeli bulunmadı. |
| 17 | `lib/konsrucu/ai-kredi.ts:67`, `:98`, `:132`, `:173`; `prisma/schema.prisma:185`, `:206` | Planlar, aktif dosya limiti, atomik AI kredisi, dönem yenileme ve token/USD kullanım defteri var. Bu ticari metering için yeniden kullanılabilir. KURUMSAL plan kredi kontrolünden muaf; sözleşmeye/maliyete göre bütçe ve aşım yönetimi gerekir. Kod içindeki model fiyatları gerçek fatura yerine kabul edilmemeli. |
| 18 | `app/(app)/abonelik/page.tsx:4`, `:135`; `app/(app)/yonetim/actions.ts:25` | Abonelik yükseltme e-posta/havale/EFT ve yönetici aktivasyonuyla yapılıyor. Ödeme sayfası “otomatik ödeme çok yakında” diyor. Tarama kapsamındaki app/lib/package.json'da iyzico checkout/webhook veya abonelik yaşam döngüsü uygulaması bulunmadı. İlk kontrollü pilot manuel satılabilir; ölçekli self-serve satış hazır sayılmaz. |
| 19 | `app/tanitim/actions.ts:31`, `:48`; `components/tanitim/demo-form.tsx:14`; `prisma/schema.prisma:733`; `app/page.tsx:3`; `app/layout.tsx:5` | Tanıtım sayfası, demo talebi action/component'i ve lead durumu mevcut; ancak DemoForm şu an tanıtım sayfasına bağlanmıyor, CTA'lar kayıt/mail akışına gidiyor. Ana kök dashboard'a gider; ayrı /tanitim var. İncelenen kodda kaynak/UTM→aktivasyon→ödeme olay zinciri veya içerik/araç kütüphanesi görünmedi. Organik büyüme altyapısı yalnız sayfa açmakla tamamlanmış değil; edinim ve aktivasyon ölçümü eklenmeli. |
| 20 | `prisma/schema.prisma:717`; `scripts/yedek-al.mjs:4`; `vitest.config.ts:14`; `package.json:6` | Sistem olay günlüğü, storage yedekleme betiği, typecheck/lint/build komutları ve 111 adet `.test.ts` dosyası var. Testler Node ortamında; konfigürasyon sahte env/DB'siz çalışmayı açıklıyor. Bu incelemede testler çalıştırılmadı; başarılı sonuç, yedekten geri dönüş provası, staging veya uçtan uca üretim güvenilirliği kanıtlanmadı. |

## Mevcut fiyatlar ve organik edinim altyapısı

Aşağıdaki rakamlar **kaynak kodda bugün görünen teklif**; canlı ödeme, müşteri satışı veya fiyat geçerliliği doğrulanmadı. Kaynaklar: `app/(app)/abonelik/page.tsx:20`, `app/tanitim/page.tsx:186`.

| Plan | Kaynaktaki fiyat | Dosya / kullanıcı | AI |
|---|---:|---|---|
| Ücretsiz | 0 TL | 20 aktif dosya, 1 kullanıcı | 25 kredi, tek sefer |
| Başlangıç | 2.250 TL/ay + KDV | 300 aktif dosya, 1 kullanıcı | 150 kredi/ay |
| Büro | 5.500 TL/ay + KDV | Sınırsız aktif dosya, 5 kullanıcı | 500 kredi/ay |
| Ek paket | 500 TL + KDV | — | 100 kredi |
| Kurumsal | Kaynakta açık fiyat yok | Sözleşmeye göre; dosya/AI kotası kontrolü muaf | Kodda kredi kontrolünden muaf |

Dosya ve AI kota denetimi kodda var; “1/5 kullanıcı” pazarlama satırlarının davet/koltuk yönetimiyle uçtan uca uygulanması ayrıca doğrulanmalı. Mevcut fiyatlar, kullanıcıların gerçekten ödeme yapmaya razı olduğunun veya destek dâhil kârlılığın kanıtı değildir.

Organik edinim açısından kaynak kod durumu:

- `/tanitim` halka açık statik tanıtım sayfası; başlık/açıklama, özellikler, süreç animasyonu, fiyatlar, kayıt CTA'ları mevcut (`app/tanitim/page.tsx:20`, `:22`, `:115`, `:180`). Ana `/` pazarlama sayfası değil; dashboard'a yönleniyor ve oturumsuz kişi login'e düşüyor (`app/page.tsx:3`, `lib/supabase/middleware.ts:36`). Marka alan adının ana sayfa deneyimi iyileştirilmeli.
- Ücretsiz plan var; fakat halka açık, oturum gerektirmeyen faiz hesaplama, Excel kontrolü, süre kontrol listesi veya belge düzenleme aracı rotası taranan `app/public` dosyalarında bulunmadı. Bunlar ayrı bir edinim yüzeyi olabilir. Hukuki tarih hesaplarını kesin hüküm gibi sunmadan girdi, kural tarihi ve avukat teyidi açıklanmalı.
- `app/public` dosyalarında sitemap/robots veya blog/rehber içerik rotası bulunmadı. Taranan app/lib/components/package.json içinde canonical, OpenGraph ve JSON-LD uygulaması bulunmadı. Sayfa title/description'ı mevcut; bunların varlığı tam SEO altyapısı demek değil. Sunucu/CDN üzerinde ayrıca tanımlı yönlendirmeler veya harici içerik sitesi incelenmedi.
- `DemoKaydi.kaynak` yalnız `tanitim` varsayılanını taşıyor (`prisma/schema.prisma:741`); UTM ve kampanya→kayıt→ilk değer→ödeme ilişkisinin kodu bulunmadı. PostHog/GA/Plausible/Vercel Analytics gibi istemci ölçümü taramada görülmedi. Haricî analytics hesabı olabileceği için “şirkette hiç ölçüm yok” sonucu çıkarılmamalı.
- `DemoForm` ve lead action'ı kaynakta var; tanıtım sayfasında component kullanılmıyor. Kayıt ve mail CTA'ları işlevsel niyet taşır, fakat mail'e giden talep ürün içi satış hunisinde otomatik izlenmez.
- Tanıtım metni “KVKK uyumlu”, “saniyeler içinde”, “kaynağı olmayan atıf yazılmaz” gibi güçlü vaatler taşıyor (`app/tanitim/page.tsx:31`, `:35`, `:40`). Bu ifadeler gerçek kabul sonuçları ve ilgili hukuki incelemeyle desteklenmeli; kod yorumları pazarlama kanıtı değildir.

## SaaS veri modeli için hedef

Önerilen üst sınır: **Organizasyon/Büro → Müvekkil → Dosya → Süre/Görev/Belge/Finans kaydı**. Kullanıcı ile Büro arasındaki üyelik rol, aktiflik, koltuk ve davet durumunu taşımalı. Müvekkil birden fazla bağımsız büroyla çalışıyorsa aynı şirketin iki bürodaki dosyaları kendiliğinden ortak görünmemeli.

Bu bir tabloyu yeniden adlandırma işi değildir. Eski sigortacı tenant kayıtlarını mevcut hukuk bürosunun altında müvekkile eşlemek, eski üyelikleri korumak, dosya/evrak depolama yollarını ve bütün sorguları büro kapsamıyla sınırlandırmak gerekir. Rücu/hasar alanları genel dosya çekirdeğine zorla genelleştirilmemeli; sigorta rücu modülünün ayrıntıları olarak korunabilir. Mevcut Proje kavramının gerçekten proje mi portföy mü müvekkil mi olduğu açık iş tanımıyla kararlaştırılmalı.

Mevcut veriyi dönüştürmeden önce tenantlar arası olumsuz erişim senaryoları, aynı kullanıcının iki büroda farklı yetkisi, pasif kullanıcı, dosya paylaşımı, dışa aktarma, dosya taşıma ve üyelik kaldırma için kabul örnekleri hazırlanmalı. Migration kuru çalışma + yedek + doğrulama sayımları + geri dönüş planıyla yürütülmeli.

## Öncelikli iş paketleri ve tahmin

Aşağıdaki tahminler kaynak incelemesinden çıkan **planlama aralıklarıdır**, teklif veya tamamlanma taahhüdü değildir. Bir kişi-gün yaklaşık bir tam geliştirici iş günüdür; hukuk uzmanı kabul zamanı ayrıca gerekir. Mevcut kodun derlenip temel senaryoları çalıştığı varsayılmıştır. Üretim sorunları, veri düzeltme ve UYAP değişiklikleri aralığı genişletir.

| Paket | Çıktı / bitiş koşulu | Efor |
|---|---|---:|
| P0: gerçek mevcut durum ve pilot ölçümü | Kurgusal tenantla kurulum; kayıt→import→belge→süre→dilekçe→tahsilat kritik senaryoları; canlı açık/kapalı özellik envanteri; ölçülen hata listesi | 5–8 kişi-gün |
| P0: büro/müvekkil ve üyelik ayrımı | Güvenli migration; merkezi yetki; rol/aktiflik kontrolleri; büro izolasyon testleri; ilk müşteri verisini taşımaya hazır akış | 15–25 kişi-gün |
| P0: UYAP ve evrak bütünlüğü | Sayfalama, yinelenme önleme, eksik belge görünürlüğü, oturum/sürüm hatası, anahtar geçişi, temsilî dosya pilotu | 10–18 kişi-gün |
| P0: süre/AI kalite kabulü | Kaynak belgesi/avukat teyidi; bildirim tercihleri; dilekçede olgu/atıf kontrol seti; işlemlerin maliyet ve süre dağılımı | 8–15 kişi-gün + hukuk uzmanı zamanı |
| P1: ilk kullanım ve taşıma | Müvekkil kurulumu, davet/koltuk, Excel sütun eşleştirme, örnek dosya, eklenti kurulum rehberi, ilk değere kadar akış | 8–12 kişi-gün |
| P1: operasyon, fatura ve destek | Seçilen ödeme sağlayıcısı, idempotent webhook, yenileme/iptal/başarısız ödeme, e-fatura bağlantısı veya belgeli manuel süreç, olay/geri dönüş provası | 10–18 kişi-gün |
| P1: organik dönüşüm altyapısı | Açık tanıtım/araç sayfaları, teknik SEO, ölçüm olayları, demo randevusu, referans izni ve vaka çalışması süreci | 5–8 kişi-gün |
| **Dar odaklı ticari sürüm toplamı** | **Paralel çalışmaya uygun toplam emek; otomatik olarak takvim süresi değildir** | **61–104 kişi-gün** |

Tablodaki 61–104 gün yalnız geliştirici uygulama eforudur (yaklaşık 12–21 kişi-hafta). QA, hukuk kabulü, ürün/tasarım, veri taşıma ve destek hazırlığı eklendiğinde **24–36 toplam kişi-hafta** daha savunulabilir bir ürünleştirme bütçesidir. İki deneyimli geliştirici + düzenli hukuk uzmanı/ürün sahibi ve QA katılımıyla **10–16 takvim haftalık** bir dar odaklı pilot ve ticari sürüm programı makul bir ilk planlama bandıdır; entegrasyon/saha doğrulaması nedeniyle kişi-günlerin basitçe ikiye bölünmesi doğru olmaz. Tek geliştirici/kurucuda 4–7 ay daha gerçekçi olabilir. Bu bant, Ofislex/Robolex ile her özellikte eşitlik anlamına gelmez.

Genel hukuk bürosu paketi için farklı dava türleri, danışmanlık/sözleşme, kişi/kurum rehberi ve taraf rolleri, ücret sözleşmeleri/cari hesap, müşteri portalı, mobil/harici takvim, ayrıntılı raporlama gibi ek kapsam gerekir. **70–110 kişi-hafta / 6–9 takvim ayı**, yaklaşık üç tam zamanlı çekirdek kapasite ve uzman katkısıyla değerlendirmeye alınabilecek bir varsayım bandıdır. Bunun kapsamı ayrıca netleştirilmelidir. Tam rakip eşitliğine tarih vermek için doğrulanmış kapsam ve ekip kapasitesi gerekli; dar ürünün üzerine koşulsuz “birkaç haftada biter” denmemeli.

## İlk müşteriye satılabilecek sınır

İlk hedef, birden çok sigorta müvekkiline ait benzer rücu/icra işlerini izleyen küçük ve orta bürolar olabilir. Kullanıcı değeri “daha çok özellik” değil; **aynı dosyayı tekrar açıp okumaya ve veriyi yeniden girmeye harcanan süreyi düşürmek, teyit bekleyen kritik işlemleri görünür kılmak ve müvekkile düzenli rapor hazırlamak** olmalı.

Satış denemesi için 3–5 kontrollü büro yeterli başlangıç olabilir. Her büroda 30–50 temsilî ve izinli dosya seçilerek dosya başına hazırlık süresi, kaynaksız/hatalı alan oranı, eksik UYAP evrakı, vadesi yaklaşan işin doğru kişiye ulaşması ve haftalık aktif kullanım ölçülür. Önerilen ticari geçiş kapısı: sıfır tenantlar arası veri erişimi bulgusu; kritik veri kaybı/yanlış hukuk işlemi olayının olmaması; ölçülmüş en az %30 zaman kazanımı hedefi; kullanıcıların onaylanan çıktıya ulaşması; birkaç büronun pilot sonrasında ödeme yapması. Bunlar gerçekleşmiş sonuçlar değil, önerilen kabul hedefleridir.

## Finansal fizibilitede kullanılacak uyarılar

AI çağrı sayısı/kredisi gelir değildir; gerçek token maliyeti, OCR, belge saklama/çıkış trafiği, başarısız tekrarlar, mail, destek ve müşteri taşıma emeği ayrı izlenmeli. “KURUMSAL = sınırsız AI” sözleşmesi ekonomik üst sınır yoksa risk yaratır. Büro başına kârlılık hesabında geliştirme emeği, kurucu satış/destek zamanı, vergi/muhasebe ve kaybedilen müşteri de hesaba katılmalı.

`docs/24-saat-satis-plani.md` tarihsel bir plan olarak yararlıdır; içindeki “rakip yok”, “fiyat doğrulandı”, “2 müşteri başabaş” ve önceki piyasa maliyetleri bugünkü doğrulanmış veri değildir. Özellikle işgücü/destek maliyetlerini dışarıda bırakan katkı payı, net şirket kârı diye sunulmamalı.

## Doğrulanmadan pazarlamada kullanılmaması gereken iddialar

- Bütün AI özellikleri şu an canlıda açık.
- Bütün UYAP evrakı ve bütün dava türleri eksiksiz destekleniyor.
- Hugo dosyaları bu repo tarafından uçtan uca otomatik indiriliyor.
- Her takip otomatik açılıyor; VKN'li şirket borçlular dâhil.
- Hiçbir süre kaçmaz / hiçbir hukuki hata olmaz.
- Tam otomatik abonelik/faturalama hazır.
- Test dosyaları bulunduğu için bütün testler geçiyor.
- Maskeleme ve RLS bulunduğu için her hukuki/güvenlik gereği tamamlanmış.

Bu raporun esas sonucu: mevcut kod güçlü bir başlangıç varlığıdır; en iyi fizibilite, genel hukuk yazılımını birebir kopyalamaktan önce rücu operasyonunda ölçülebilir ve güvenilir bir ticari ürüne ulaşmaktır.
