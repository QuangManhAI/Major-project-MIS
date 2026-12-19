// Máy chấm công TPC: điện thoại đóng vai máy chấm công, gọi thẳng API Kiosk của Odoo.
// Luồng: chọn nhân viên -> nhập PIN -> Odoo ghi vào ca / ra ca -> báo kết quả 3 giây -> quay lại.
import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { ActivityIndicator, FlatList, Pressable, StyleSheet, Text, TextInput, Vibration, View } from 'react-native';
import { StatusBar } from 'expo-status-bar';
import { SafeAreaProvider, SafeAreaView } from 'react-native-safe-area-context';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { useKeepAwake } from 'expo-keep-awake';
import { getEmployees, parseKioskUrl, punch } from './odoo';

const KEY_CFG = 'tpc_cfg';
const KEY_LOG = 'tpc_log';
const LOG_MAX = 200;
const RESULT_MS = 3000;
const PIN_IDLE_MS = 20000;

const C = {
  bg: '#14161a', panel: '#1f2228', line: '#2c3038', text: '#f2f3f5', dim: '#9aa0a8',
  red: '#d62828', green: '#2a9d4b', blue: '#2b6cb0', key: '#2a2e35',
};

const THU = ['Chủ nhật', 'Thứ Hai', 'Thứ Ba', 'Thứ Tư', 'Thứ Năm', 'Thứ Sáu', 'Thứ Bảy'];
const p2 = (n) => String(n).padStart(2, '0');
const hhmm = (d) => `${p2(d.getHours())}:${p2(d.getMinutes())}`;
const hhmmss = (d) => `${hhmm(d)}:${p2(d.getSeconds())}`;
const ddmm = (d) => `${p2(d.getDate())}/${p2(d.getMonth() + 1)}/${d.getFullYear()}`;
const gio = (h) => `${Math.floor(h)} giờ ${p2(Math.round((h % 1) * 60))} phút`;
const initials = (name) => name.split(' ').filter(Boolean).slice(-2).map((w) => w[0]).join('').toUpperCase();
// bỏ dấu để tìm "han" ra "Hân"
const plain = (s) => s.normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/đ/g, 'd').replace(/Đ/g, 'D').toLowerCase();

export default function App() {
  const [cfg, setCfg] = useState(undefined); // undefined = đang tải, null = chưa cài đặt
  const [screen, setScreen] = useState('list'); // list | pin | result | log | setup
  const [log, setLog] = useState([]);
  useKeepAwake(); // máy chấm công không được tắt màn hình

  useEffect(() => {
    (async () => {
      try {
        const [c, l] = await Promise.all([AsyncStorage.getItem(KEY_CFG), AsyncStorage.getItem(KEY_LOG)]);
        setCfg(c ? JSON.parse(c) : null);
        setLog(l ? JSON.parse(l) : []);
      } catch {
        setCfg(null);
      }
    })();
  }, []);

  const saveCfg = async (c) => {
    await AsyncStorage.setItem(KEY_CFG, JSON.stringify(c));
    setCfg(c);
    setScreen('list');
  };

  // Nhật ký trong máy, giống bộ nhớ log của máy chấm công thật
  const addLog = useCallback((entry) => {
    setLog((old) => {
      const next = [entry, ...old].slice(0, LOG_MAX);
      AsyncStorage.setItem(KEY_LOG, JSON.stringify(next)).catch(() => {});
      return next;
    });
  }, []);

  let body;
  if (cfg === undefined) body = <ActivityIndicator style={{ flex: 1 }} color={C.text} />;
  else if (cfg === null || screen === 'setup') body = <Setup cfg={cfg} onSave={saveCfg} onCancel={cfg ? () => setScreen('list') : null} />;
  else if (screen === 'log') body = <LogScreen log={log} onBack={() => setScreen('list')} />;
  else body = <Kiosk cfg={cfg} addLog={addLog} onSettings={() => setScreen('setup')} onLog={() => setScreen('log')} />;

  return (
    <SafeAreaProvider>
      <SafeAreaView style={s.root}>
        <StatusBar style="light" />
        {body}
      </SafeAreaView>
    </SafeAreaProvider>
  );
}

// ---------- Màn hình máy chấm công ----------
function Kiosk({ cfg, addLog, onSettings, onLog }) {
  const [now, setNow] = useState(new Date());
  const [emps, setEmps] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [query, setQuery] = useState('');
  const [selected, setSelected] = useState(null);
  const [result, setResult] = useState(null);
  // giữ nguyên hàm qua các lần đồng hồ chạy, để bộ đếm 20 giây của màn hình PIN không bị đặt lại
  const cancelPin = useCallback(() => setSelected(null), []);

  useEffect(() => {
    const t = setInterval(() => setNow(new Date()), 1000);
    return () => clearInterval(t);
  }, []);

  const load = useCallback(async () => {
    try {
      setEmps(await getEmployees(cfg));
      setError('');
    } catch (e) {
      setError(e.name === 'AbortError' ? 'Không kết nối được Odoo' : e.message);
    } finally {
      setLoading(false);
    }
  }, [cfg]);

  // tải danh sách lúc mở máy và mỗi phút một lần (cập nhật ai đang trong ca)
  useEffect(() => {
    load();
    const t = setInterval(load, 60000);
    return () => clearInterval(t);
  }, [load]);

  // tìm theo tên hoặc mã: gõ "007", "7" hay "tpc007" đều ra TPC007;
  // gõ không dấu thì so không dấu ("han" ra Hân), gõ có dấu thì so đúng dấu ("Hân" chỉ ra Hân)
  const list = useMemo(() => {
    const raw = query.normalize('NFC').toLowerCase().replace(/\s+/g, '');
    if (!raw) return emps;
    const q = plain(raw);
    const accented = q !== raw;
    return emps.filter((e) => {
      const name = e.name.normalize('NFC').toLowerCase().replace(/\s+/g, '');
      return (accented ? name.includes(raw) : plain(name).includes(q)) || e.code.toLowerCase().includes(q);
    });
  }, [emps, query]);

  const onPunch = async (pin) => {
    const emp = selected;
    const at = new Date();
    try {
      const r = await punch(cfg, emp.id, pin);
      if (!r) {
        Vibration.vibrate([0, 150, 100, 150]);
        setResult({ ok: false, title: 'Sai mã PIN', sub: emp.name });
        addLog({ t: at.toISOString(), name: emp.name, type: 'Sai PIN' });
      } else {
        Vibration.vibrate(120);
        const type = r.checkedIn ? 'VÀO CA' : 'RA CA';
        setResult({
          ok: true, checkedIn: r.checkedIn, title: `${type} ${hhmm(at)}`, sub: emp.name,
          note: r.checkedIn ? 'Chúc bạn làm việc vui vẻ!' : `Lượt vừa rồi: ${gio(r.workedHours)}`,
        });
        addLog({ t: at.toISOString(), name: emp.name, type });
        setEmps((old) => old.map((e) => (e.id === emp.id ? { ...e, checkedIn: r.checkedIn } : e)));
      }
    } catch (e) {
      Vibration.vibrate([0, 400]);
      setResult({ ok: false, title: 'Lỗi kết nối', sub: e.name === 'AbortError' ? 'Odoo không phản hồi' : e.message });
      addLog({ t: at.toISOString(), name: emp.name, type: 'Lỗi gửi' });
    }
    setSelected(null);
    setQuery('');
  };

  useEffect(() => {
    if (!result) return;
    const t = setTimeout(() => setResult(null), RESULT_MS);
    return () => clearTimeout(t);
  }, [result]);

  if (result) return <Result result={result} onClose={() => setResult(null)} />;
  if (selected) return <PinPad emp={selected} onSubmit={onPunch} onCancel={cancelPin} />;

  const inCount = emps.filter((e) => e.checkedIn).length;
  return (
    <View style={{ flex: 1 }}>
      {/* giữ lâu tiêu đề để vào cài đặt, giống phím Menu ẩn của máy thật */}
      <Pressable onLongPress={onSettings} delayLongPress={1500} style={s.header}>
        <Text style={s.brand}>{cfg.machineName || 'TPC – MÁY CHẤM CÔNG'}</Text>
        <Text style={s.clock}>{hhmmss(now)}</Text>
        <Text style={s.date}>{THU[now.getDay()]}, {ddmm(now)}</Text>
      </Pressable>

      <View style={s.toolbar}>
        <TextInput
          style={s.search} value={query} onChangeText={setQuery}
          placeholder="Tìm tên hoặc mã (vd: 007)…" placeholderTextColor={C.dim}
        />
        <Pressable style={s.toolBtn} onPress={onLog}><Text style={s.toolTxt}>Nhật ký</Text></Pressable>
      </View>
      <Text style={s.count}>{emps.length} nhân viên · {inCount} đang trong ca</Text>

      {error ? (
        <View style={s.errorBox}>
          <Text style={s.errorTxt}>{error}</Text>
          <Pressable onPress={() => { setLoading(true); load(); }}><Text style={s.retry}>Thử lại</Text></Pressable>
        </View>
      ) : null}

      {loading ? <ActivityIndicator style={{ marginTop: 40 }} color={C.text} /> : (
        <FlatList
          data={list}
          keyExtractor={(e) => String(e.id)}
          keyboardShouldPersistTaps="handled"
          onRefresh={load}
          refreshing={false}
          renderItem={({ item }) => (
            <Pressable style={({ pressed }) => [s.row, pressed && { backgroundColor: C.line }]} onPress={() => setSelected(item)}>
              <View style={s.avatar}><Text style={s.avatarTxt}>{initials(item.name)}</Text></View>
              <View style={{ flex: 1 }}>
                <Text style={s.name}>{item.name}</Text>
                <Text style={s.job}>{[item.code, item.job].filter(Boolean).join(' · ')}</Text>
              </View>
              <View style={[s.dot, { backgroundColor: item.checkedIn ? C.green : C.line }]} />
            </Pressable>
          )}
          ListEmptyComponent={<Text style={s.empty}>Không có nhân viên phù hợp</Text>}
        />
      )}
    </View>
  );
}

// ---------- Bàn phím PIN ----------
function PinPad({ emp, onSubmit, onCancel }) {
  const [pin, setPin] = useState('');
  const [busy, setBusy] = useState(false);
  const idle = useRef(null);

  // để quên trên màn hình PIN thì tự quay lại danh sách
  useEffect(() => {
    clearTimeout(idle.current);
    idle.current = setTimeout(onCancel, PIN_IDLE_MS);
    return () => clearTimeout(idle.current);
  }, [pin, onCancel]);

  const press = async (k) => {
    if (busy) return;
    if (k === '⌫') return setPin((p) => p.slice(0, -1));
    if (k === 'OK') {
      if (!pin) return;
      setBusy(true);
      await onSubmit(pin);
      return;
    }
    if (pin.length < 8) setPin((p) => p + k);
  };

  const keys = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '⌫', '0', 'OK'];
  return (
    <View style={s.pinWrap}>
      <View style={s.avatarBig}><Text style={s.avatarBigTxt}>{initials(emp.name)}</Text></View>
      <Text style={s.pinName}>{emp.name}</Text>
      <Text style={s.job}>{[emp.code, emp.job].filter(Boolean).join(' · ')}</Text>
      <Text style={s.job}>{emp.checkedIn ? 'Đang trong ca → sẽ RA CA' : 'Chưa vào ca → sẽ VÀO CA'}</Text>
      <Text style={s.pinLabel}>Nhập mã PIN</Text>
      <View style={s.dots}>
        {Array.from({ length: Math.max(4, pin.length) }).map((_, i) => (
          <View key={i} style={[s.pinDot, i < pin.length && { backgroundColor: C.text }]} />
        ))}
      </View>
      <View style={s.pad}>
        {keys.map((k) => (
          <Pressable
            key={k} onPress={() => press(k)}
            style={({ pressed }) => [s.key, k === 'OK' && { backgroundColor: C.green }, pressed && { opacity: 0.6 }]}
          >
            {busy && k === 'OK' ? <ActivityIndicator color="#fff" /> : <Text style={s.keyTxt}>{k}</Text>}
          </Pressable>
        ))}
      </View>
      <Pressable onPress={onCancel} style={s.cancel}><Text style={s.cancelTxt}>Huỷ</Text></Pressable>
    </View>
  );
}

// ---------- Kết quả chấm công ----------
function Result({ result, onClose }) {
  const bg = !result.ok ? C.red : result.checkedIn ? C.green : C.blue;
  return (
    <Pressable style={[s.result, { backgroundColor: bg }]} onPress={onClose}>
      <Text style={s.resultIcon}>{result.ok ? '✔' : '✖'}</Text>
      <Text style={s.resultTitle}>{result.title}</Text>
      <Text style={s.resultSub}>{result.sub}</Text>
      {result.note ? <Text style={s.resultNote}>{result.note}</Text> : null}
    </Pressable>
  );
}

// ---------- Nhật ký máy ----------
function LogScreen({ log, onBack }) {
  return (
    <View style={{ flex: 1 }}>
      <View style={s.topBar}>
        <Pressable onPress={onBack}><Text style={s.back}>‹ Quay lại</Text></Pressable>
        <Text style={s.topTitle}>Nhật ký máy ({log.length})</Text>
      </View>
      <FlatList
        data={log}
        keyExtractor={(e, i) => e.t + i}
        renderItem={({ item }) => {
          const d = new Date(item.t);
          const color = item.type === 'VÀO CA' ? C.green : item.type === 'RA CA' ? C.blue : C.red;
          return (
            <View style={s.logRow}>
              <Text style={s.logTime}>{ddmm(d).slice(0, 5)} {hhmmss(d)}</Text>
              <Text style={s.logName} numberOfLines={1}>{item.name}</Text>
              <Text style={[s.logType, { color }]}>{item.type}</Text>
            </View>
          );
        }}
        ListEmptyComponent={<Text style={s.empty}>Chưa có lượt chấm công nào</Text>}
      />
    </View>
  );
}

// ---------- Cài đặt (lần đầu, hoặc giữ lâu tiêu đề) ----------
function Setup({ cfg, onSave, onCancel }) {
  const [url, setUrl] = useState(cfg ? `${cfg.baseUrl}/hr_attendance/${cfg.token}` : '');
  const [machineName, setMachineName] = useState(cfg?.machineName || 'TPC – MÁY CHẤM CÔNG 01');
  const [msg, setMsg] = useState('');
  const [busy, setBusy] = useState(false);

  const save = async () => {
    const parsed = parseKioskUrl(url);
    if (!parsed) return setMsg('Đường link không đúng dạng https://…/hr_attendance/<mã>');
    setBusy(true);
    setMsg('Đang kiểm tra kết nối…');
    try {
      await getEmployees(parsed);
    } catch (e) {
      setBusy(false);
      return setMsg('Không kết nối được: ' + (e.name === 'AbortError' ? 'Odoo không phản hồi' : e.message));
    }
    await onSave({ ...parsed, machineName: machineName.trim() });
  };

  return (
    <View style={s.setup}>
      <Text style={s.topTitle}>Cài đặt máy chấm công</Text>
      <Text style={s.label}>Đường link Kiosk của Odoo</Text>
      <Text style={s.hint}>Odoo → Chấm công → Cấu hình → Chế độ Kiosk → sao chép đường link</Text>
      <TextInput
        style={s.input} value={url} onChangeText={setUrl} autoCapitalize="none" autoCorrect={false}
        placeholder="https://edu-tpc.odoo.com/hr_attendance/…" placeholderTextColor={C.dim}
      />
      <Text style={s.label}>Tên máy</Text>
      <TextInput style={s.input} value={machineName} onChangeText={setMachineName} />
      <Pressable style={[s.saveBtn, busy && { opacity: 0.6 }]} onPress={save} disabled={busy}>
        <Text style={s.saveTxt}>Kiểm tra và lưu</Text>
      </Pressable>
      {msg ? <Text style={s.hint}>{msg}</Text> : null}
      {onCancel ? <Pressable onPress={onCancel} style={s.cancel}><Text style={s.cancelTxt}>Huỷ</Text></Pressable> : null}
    </View>
  );
}

const s = StyleSheet.create({
  root: { flex: 1, backgroundColor: C.bg },
  header: { alignItems: 'center', paddingVertical: 18, backgroundColor: C.red },
  brand: { color: '#fff', fontSize: 15, fontWeight: '700', letterSpacing: 1 },
  clock: { color: '#fff', fontSize: 52, fontWeight: '200', fontVariant: ['tabular-nums'] },
  date: { color: '#ffe3e3', fontSize: 15 },
  toolbar: { flexDirection: 'row', padding: 12, gap: 8 },
  search: { flex: 1, backgroundColor: C.panel, color: C.text, borderRadius: 10, paddingHorizontal: 14, fontSize: 16, height: 46 },
  toolBtn: { backgroundColor: C.panel, borderRadius: 10, paddingHorizontal: 14, justifyContent: 'center' },
  toolTxt: { color: C.text, fontSize: 15 },
  count: { color: C.dim, fontSize: 13, paddingHorizontal: 16, paddingBottom: 6 },
  errorBox: { margin: 12, padding: 12, borderRadius: 10, backgroundColor: '#3a1416', flexDirection: 'row', alignItems: 'center' },
  errorTxt: { color: '#ffb3b3', flex: 1 },
  retry: { color: '#fff', fontWeight: '700', marginLeft: 12 },
  row: { flexDirection: 'row', alignItems: 'center', paddingHorizontal: 16, paddingVertical: 10, borderBottomWidth: 1, borderBottomColor: C.line },
  avatar: { width: 42, height: 42, borderRadius: 21, backgroundColor: C.key, alignItems: 'center', justifyContent: 'center', marginRight: 12 },
  avatarTxt: { color: C.text, fontWeight: '700' },
  name: { color: C.text, fontSize: 17 },
  job: { color: C.dim, fontSize: 13, marginTop: 2 },
  dot: { width: 12, height: 12, borderRadius: 6 },
  empty: { color: C.dim, textAlign: 'center', marginTop: 40 },
  pinWrap: { flex: 1, alignItems: 'center', paddingTop: 28, paddingHorizontal: 16 },
  avatarBig: { width: 72, height: 72, borderRadius: 36, backgroundColor: C.key, alignItems: 'center', justifyContent: 'center' },
  avatarBigTxt: { color: C.text, fontSize: 26, fontWeight: '700' },
  pinName: { color: C.text, fontSize: 22, fontWeight: '600', marginTop: 10 },
  pinLabel: { color: C.dim, marginTop: 24 },
  dots: { flexDirection: 'row', gap: 14, marginVertical: 16 },
  pinDot: { width: 16, height: 16, borderRadius: 8, borderWidth: 2, borderColor: C.text },
  pad: { flexDirection: 'row', flexWrap: 'wrap', width: 288, justifyContent: 'space-between', rowGap: 12 },
  key: { width: 88, height: 70, borderRadius: 14, backgroundColor: C.key, alignItems: 'center', justifyContent: 'center' },
  keyTxt: { color: C.text, fontSize: 28 },
  cancel: { marginTop: 18, padding: 10 },
  cancelTxt: { color: C.dim, fontSize: 16 },
  result: { flex: 1, alignItems: 'center', justifyContent: 'center', padding: 24 },
  resultIcon: { color: '#fff', fontSize: 90 },
  resultTitle: { color: '#fff', fontSize: 40, fontWeight: '700', marginTop: 8, textAlign: 'center' },
  resultSub: { color: '#fff', fontSize: 22, marginTop: 8, textAlign: 'center' },
  resultNote: { color: '#ffffffcc', fontSize: 16, marginTop: 16 },
  topBar: { flexDirection: 'row', alignItems: 'center', padding: 16, gap: 16 },
  back: { color: C.text, fontSize: 17 },
  topTitle: { color: C.text, fontSize: 18, fontWeight: '700' },
  logRow: { flexDirection: 'row', paddingHorizontal: 16, paddingVertical: 10, borderBottomWidth: 1, borderBottomColor: C.line },
  logTime: { color: C.dim, width: 120, fontVariant: ['tabular-nums'] },
  logName: { color: C.text, flex: 1 },
  logType: { width: 70, textAlign: 'right', fontWeight: '700' },
  setup: { flex: 1, padding: 20 },
  label: { color: C.text, marginTop: 20, fontWeight: '600' },
  hint: { color: C.dim, marginTop: 8 },
  input: { backgroundColor: C.panel, color: C.text, borderRadius: 10, paddingHorizontal: 14, height: 48, marginTop: 8 },
  saveBtn: { backgroundColor: C.red, borderRadius: 10, alignItems: 'center', padding: 14, marginTop: 24 },
  saveTxt: { color: '#fff', fontWeight: '700', fontSize: 16 },
});
