import 'package:flutter/material.dart';
import '../api.dart';
import 'login_screen.dart';

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  int _index = 0;
  List<Map<String, dynamic>> _children = [];
  Map<String, dynamic>? _activeChild;
  String? _error;

  final _question = TextEditingController();
  final _aiResult = TextEditingController();
  final _obsCategory = TextEditingController(text: 'Motorik');
  final _obsNote = TextEditingController();

  static const _nav = ['Beranda', 'Keluarga', 'Belajar', 'Konsultasi AI', 'Pengaturan'];

  @override
  void initState() {
    super.initState();
    _loadChildren();
  }

  Future<void> _loadChildren() async {
    try {
      final kids = await api.children();
      setState(() {
        _children = kids;
        _activeChild = kids.isNotEmpty ? kids.first : null;
      });
    } catch (e) {
      setState(() => _error = e.toString());
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Generasi Emas Indonesia'),
        actions: [
          IconButton(
            icon: const Icon(Icons.logout),
            onPressed: () async {
              await api.setToken(null);
              if (!mounted) return;
              Navigator.of(context).pushReplacement(const MaterialPageRoute(builder: (_) => LoginScreen()));
            },
          ),
        ],
      ),
      drawer: Drawer(
        child: ListView(
          padding: const EdgeInsets.all(8),
          children: ListTile.separated(
            leading: const Icon(Icons.menu),
            selectedColor: Theme.of(context).colorScheme.primary,
            selected: true,
            onTap: (i) => setState(() => _index = i),
            tiles: List.generate(_nav.length, (i) => ListTile(title: Text(_nav[i]))),
            separatorBuilder: (_, __) => const Divider(height: 1),
          ),
        ),
      ),
      body: _body(),
    );
  }

  Widget _body() {
    switch (_index) {
      case 0:
        return _HomeTab(activeChild: _activeChild, children: _children, onPick: _pickChild);
      case 1:
        return _FamilyTab(onReload: _loadChildren, activeChild: _activeChild, children: _children, onPick: _pickChild);
      case 2:
        return _LearnTab(activeChild: _activeChild);
      case 3:
        return _ConsultationTab(
          activeChild: _activeChild,
          children: _children,
          onPick: _pickChild,
          question: _question,
          result: _aiResult,
        );
      case 4:
        return const _SettingsTab();
      default:
        return const SizedBox();
    }
  }

  void _pickChild(Map<String, dynamic>? child) {
    setState(() => _activeChild = child);
  }
}

/* ---------------- Beranda ---------------- */
class _HomeTab extends StatelessWidget {
  final Map<String, dynamic>? activeChild;
  final List<Map<String, dynamic>> children;
  final ValueChanged<Map<String, dynamic>?> onPick;

  const _HomeTab({required this.activeChild, required this.children, required this.onPick});

  @override
  Widget build(BuildContext context) {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          _HeroBanner(),
          const SizedBox(height: 16),
          Card(child: _childCard(context)),
          const SizedBox(height: 16),
          Card(
            child: const Padding(
              padding: EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text('Akses Cepat', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
                  SizedBox(height: 10),
                  Text('AI GEI adalah asisten edukasi keluarga — bukan pengganti dokter, psikolog, atau tenaga profesional.'),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _childCard(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.all(16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Text('Profil Anak', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
          if (children.isEmpty)
            const Padding(
              padding: EdgeInsets.only(top: 8),
              child: Text('Belum ada profil anak. Buat di menu Keluarga.', style: TextStyle(color: Colors.grey)),
            )
          else ...[
            const SizedBox(height: 8),
            DropdownButtonHideUnderline(
              child: DropdownButton<String>(
                value: activeChild?['id'],
                isExpanded: true,
                items: [
                  const DropdownMenuItem(value: '', child: Text('— pilih —')),
                  ...children.map((c) => DropdownMenuItem(
                        value: c['id'] as String,
                        child: Text('${c['name']} (usia ${c['age']})'),
                      )),
                ],
                onChanged: (v) {
                  if (v == null || v.isEmpty) return;
                  onPick(children.firstWhere((c) => c['id'] == v));
                },
              ),
            ),
            if (activeChild != null) ...[
              const SizedBox(height: 8),
              _pill('Kelompok usia ${activeChild!['age_group']}', Colors.green),
            ],
          ],
        ],
      ),
    );
  }
}

/* ---------------- Keluarga ---------------- */
class _FamilyTab extends StatefulWidget {
  final ValueChanged onReload;
  final Map<String, dynamic>? activeChild;
  final List<Map<String, dynamic>> children;
  final ValueChanged<Map<String, dynamic>?> onPick;

  const _FamilyTab({required this.onReload, required this.activeChild, required this.children, required this.onPick});

  @override
  State<_FamilyTab> createState() => _FamilyTabState();
}

class _FamilyTabState extends State<_FamilyTab> {
  final _familyName = TextEditingController();
  final _childName = TextEditingController();
  final _birth = TextEditingController();
  String? _error;

  @override
  Widget build(BuildContext context) {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Card(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text('Keluarga', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
                  if (_error != null) Text(_error!, style: const TextStyle(color: Colors.red)),
                  TextField(controller: _familyName, decoration: const InputDecoration(hintText: 'Nama keluarga', border: OutlineInputBorder())),
                  const SizedBox(height: 10),
                  ElevatedButton(
                    onPressed: () async {
                      try {
                        await api.createFamily(_familyName.text.trim());
                        _familyName.clear();
                        widget.onReload();
                      } catch (e) {
                        setState(() => _error = e.toString());
                      }
                    },
                    child: const Text('Buat keluarga'),
                  ),
                ],
              ),
            ),
          ),
          const SizedBox(height: 12),
          Card(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text('Profil Anak', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
                  const SizedBox(height: 6),
                  TextField(controller: _childName, decoration: const InputDecoration(hintText: 'Nama anak', border: OutlineInputBorder())),
                  const SizedBox(height: 8),
                  TextField(
                    controller: _birth,
                    decoration: const InputDecoration(hintText: 'Tanggal lahir (YYYY-MM-DD)', border: OutlineInputBorder()),
                  ),
                  const SizedBox(height: 10),
                  ElevatedButton(
                    onPressed: () async {
                      final families = await api.families();
                      if (families.isEmpty) {
                        setState(() => _error = 'Buat keluarga terlebih dahulu.');
                        return;
                      }
                      try {
                        await api.createChild(families.first['id'] as String, _childName.text.trim(), _birth.text.trim());
                        _childName.clear();
                        _birth.clear();
                        widget.onReload();
                      } catch (e) {
                        setState(() => _error = e.toString());
                      }
                    },
                    child: const Text('Simpan profil anak'),
                  ),
                  const SizedBox(height: 14),
                  for (var c in widget.children)
                    Padding(
                      padding: const EdgeInsets.only(bottom: 8),
                      child: Row(
                        mainAxisAlignment: MainAxisAlignment.spaceBetween,
                        children: [
                          Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(c['name'] as String, style: const TextStyle(fontWeight: FontWeight.w600)),
                              const _muted('Usia ${c['age']} · kelompok ${c['age_group']}'),
                            ],
                          ),
                          _pill(c['age_group'] as String, Colors.green),
                        ],
                      ),
                    ),
                  if (widget.children.isEmpty) const _muted('Belum ada profil anak.'),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }
}

/* ---------------- Belajar ---------------- */
class _LearnTab extends StatefulWidget {
  final Map<String, dynamic>? activeChild;
  const _LearnTab({required this.activeChild});

  @override
  State<_LearnTab> createState() => _LearnTabState();
}

class _LearnTabState extends State<_LearnTab> {
  final _groups = ['', '0-2', '3-5', '6-9', '10-12', '13-15', '16-18'];
  String _group = '';
  List<Map<String, dynamic>> _items = [];
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    setState(() => _loading = true);
    try {
      _items = await api.contents(_group.isEmpty ? null : _group);
    } catch (_) {
      _items = [];
    }
    if (mounted) setState(() => _loading = false);
  }

  @override
  Widget build(BuildContext context) {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Card(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Row(
                children: [
                  Expanded(
                    child: DropdownButtonHideUnderline(
                      child: DropdownButton<String>(
                        value: _group,
                        isExpanded: true,
                        items: _groups.map((g) => DropdownMenuItem(value: g, child: Text(_groupLabel(g)))).toList(),
                        onChanged: (v) {
                          setState(() => _group = v ?? '');
                          _load();
                        },
                      ),
                    ),
                  ),
                  if (widget.activeChild != null) ...[const SizedBox(width: 12), _pill(widget.activeChild!['age_group'] as String, Colors.green)],
                ],
              ),
            ),
          ),
          if (_loading) const Padding(padding: EdgeInsets.all(16), child: Text('Memuat…')),
          if (!_loading && _items.isEmpty) const Padding(padding: EdgeInsets.all(16), child: Text('Belum ada materi.')),
          ..._items.map((c) => Card(
                child: Padding(
                  padding: const EdgeInsets.all(16),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        children: [
                          Expanded(child: Text(c['title'] as String, style: const TextStyle(fontWeight: FontWeight.bold))),
                        ],
                      ),
                      const SizedBox(height: 6),
                      Wrap(spacing: 6, children: (c['age_groups'] as List).map((g) => _pill(g as String, Colors.blueGrey)).toList()),
                      const SizedBox(height: 8),
                      Text(c['body'] as String, maxLines: 4, overflow: TextOverflow.ellipsis,
                          style: const TextStyle(color: Colors.grey)),
                    ],
                  ),
                ),
              )),
        ],
      ),
    );
  }

  String _groupLabel(String g) => g.isEmpty ? 'Semua' : '$g tahun';
}

/* ---------------- Konsultasi AI ---------------- */
class _ConsultationTab extends StatefulWidget {
  final Map<String, dynamic>? activeChild;
  final List<Map<String, dynamic>> children;
  final ValueChanged<Map<String, dynamic>?> onPick;
  final TextEditingController question;
  final TextEditingController result;

  const _ConsultationTab({
    required this.activeChild,
    required this.children,
    required this.onPick,
    required this.question,
    required this.result,
  });

  @override
  State<_ConsultationTab> createState() => _ConsultationTabState();
}

class _ConsultationTabState extends State<_ConsultationTab> {
  bool _busy = false;
  bool _escalated = false;
  List<Map<String, dynamic>> _sources = [];

  Future<void> _ask() async {
    if (widget.question.text.trim().isEmpty) return;
    setState(() {
      _busy = true;
      _escalated = false;
      _sources = [];
      widget.result.clear();
    });
    try {
      final res = await api.consult(
        widget.question.text.trim(),
        widget.activeChild?['id'] as String?,
      );
      widget.result.text = res['answer'] as String;
      setState(() {
        _escalated = res['escalated'] as bool;
        _sources = (res['sources'] as List).cast<Map<String, dynamic>>().toList();
      });
    } catch (e) {
      widget.result.text = 'Error: $e';
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Card(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text('Konsultasi AI — Parenting', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
                  const SizedBox(height: 6),
                  const _muted('AI GEI adalah asisten edukasi keluarga berdasarkan sumber terkurasi. Tidak mendiagnosis dan tidak menggantikan tenaga profesional.'),
                  if (widget.children.isNotEmpty) ...[
                    const SizedBox(height: 8),
                    DropdownButtonHideUnderline(
                      child: DropdownButton<String>(
                        value: widget.activeChild?['id'],
                        isExpanded: true,
                        items: [
                          const DropdownMenuItem(value: '', child: Text('— tidak terkait —')),
                          ...widget.children.map((c) => DropdownMenuItem(
                                value: c['id'] as String,
                                child: Text('${c['name']} (${c['age_group']})'),
                              )),
                        ],
                        onChanged: (v) {
                          if (v == null || v.isEmpty) return;
                          widget.onPick(widget.children.firstWhere((c) => c['id'] == v));
                        },
                      ),
                    ),
                  ],
                  const SizedBox(height: 8),
                  TextField(
                    controller: widget.question,
                    maxLines: 3,
                    decoration: const InputDecoration(
                      hintText: 'Contoh: Bagaimana membantu anak yang sedang marah?',
                      border: OutlineInputBorder(),
                    ),
                  ),
                  const SizedBox(height: 10),
                  ElevatedButton(onPressed: _busy ? null : _ask, child: Text(_busy ? 'Memproses…' : 'Tanya AI')),
                ],
              ),
            ),
          ),
          if (widget.result.text.isNotEmpty) ...[
            const SizedBox(height: 12),
            Card(
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        const Text('Jawaban', style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
                        _escalated ? _pill('Eskalasi keselamatan', Colors.red) : _pill('Berbasis sumber', Colors.green),
                      ],
                    ),
                    const SizedBox(height: 8),
                    Container(
                      padding: const EdgeInsets.all(12),
                      decoration: BoxDecoration(color: const Color(0xFFF8FAFF), borderRadius: BorderRadius.circular(10)),
                      child: Text(widget.result.text),
                    ),
                    if (_sources.isNotEmpty) ...[
                      const SizedBox(height: 8),
                      const Text('Sumber:', style: TextStyle(fontWeight: FontWeight.w600)),
                      const SizedBox(height: 4),
                      ..._sources.map((s) => Padding(
                        padding: const EdgeInsets.only(bottom: 2),
                        child: Text('• ${s['title']} — ${s['source']}', style: const TextStyle(fontSize: 13, color: Colors.grey)),
                      )),
                    ],
                  ],
                ),
              ),
            ),
          ],
        ],
      ),
    );
  }
}

/* ---------------- Pengaturan ---------------- */
class _SettingsTab extends StatefulWidget {
  const _SettingsTab({super.key});

  @override
  State<_SettingsTab> createState() => _SettingsTabState();
}

class _SettingsTabState extends State<_SettingsTab> {
  String? _msg;
  String? _privacy;

  Future<void> _doAction(String action) async {
    try {
      final res = await api.privacyAction(action);
      setState(() => _privacy = _format(res));
    } catch (e) {
      setState(() => _privacy = 'Error: $e');
    }
  }

  String _format(Map<String, dynamic> m) {
    return m.entries.map((e) => '${e.key}: ${e.value}').join('\n');
  }

  @override
  Widget build(BuildContext context) {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Card(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text('Hak & Pengolahan Data', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
                  const SizedBox(height: 8),
                  const _muted('Data anak hanya digunakan untuk fungsi yang benar-benar diperlukan. GEI menerapkan data minimum, enkripsi, dan audit log.'),
                  const SizedBox(height: 12),
                  Row(
                    children: [
                      ElevatedButton(onPressed: () => _doAction('download_summary'), child: const Text('Lihat data yang disimpan')),
                      const SizedBox(width: 12),
                      ElevatedButton(onPressed: () => _doAction('request_deletion'), style: ElevatedButton.styleFrom(backgroundColor: Colors.red), child: const Text('Minta penghapusan')),
                    ],
                  ),
                  if (_privacy != null) ...[
                    const SizedBox(height: 12),
                    Container(padding: const EdgeInsets.all(10), child: Text(_privacy!)),
                  ],
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }
}

/* ---------------- shared widgets ---------------- */
Widget _pill(String label, Color color) {
  return Container(
    padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 3),
    decoration: BoxDecoration(color: color.withOpacity(0.12), borderRadius: BorderRadius.circular(999)),
    child: Text(label, style: TextStyle(color: color, fontSize: 12, fontWeight: FontWeight.w700)),
  );
}

Widget _muted(String text) => Text(text, style: const TextStyle(color: Colors.grey, fontSize: 13));

Widget _HeroBanner() {
  return Container(
    height: 120,
    padding: const EdgeInsets.all(20),
    decoration: BoxDecoration(
      gradient: const LinearGradient(begin: Alignment.topLeft, end: Alignment.bottomRight,
          colors: [Color(0xFF2F5BEA), Color(0xFF6A8BFF)]),
      borderRadius: BorderRadius.circular(16),
    ),
    child: const Column(
      mainAxisAlignment: MainAxisAlignment.center,
      children: [
        Text('Generasi Emas Indonesia', style: TextStyle(color: Colors.white, fontSize: 22, fontWeight: FontWeight.bold)),
        SizedBox(height: 6),
        Text('Dampingi pertumbuhan anak melalui pengasuhan, perkembangan, dan konsultasi AI yang bertanggung jawab.',
            style: TextStyle(color: Colors.white87, fontSize: 13)),
      ],
    ),
  );
}
