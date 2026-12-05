import 'package:flutter/material.dart';
import '../api.dart';

class LoginScreen extends StatefulWidget {
  const LoginScreen({super.key});

  @override
  State<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends State<LoginScreen> {
  bool _login = true;
  final _email = TextEditingController();
  final _name = TextEditingController();
  final _password = TextEditingController();
  bool _busy = false;
  String? _error;

  Future<void> _submit() async {
    setState(() {
      _error = null;
      _busy = true;
    });
    try {
      if (_login) {
        final res = await api.login(_email.text.trim(), _password.text);
        await api.setToken(res['access_token'] as String);
      } else {
        await api.register(_email.text.trim(), _name.text.trim(), _password.text);
        final res = await api.login(_email.text.trim(), _password.text);
        await api.setToken(res['access_token'] as String);
      }
      if (!mounted) return;
      Navigator.of(context).pushReplacement(const MaterialPageRoute(builder: (_) => HomeScreen()));
    } catch (e) {
      if (!mounted) return;
      setState(() => _error = e.toString());
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(24),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              const SizedBox(height: 40),
              const _Hero(),
              const SizedBox(height: 24),
              Container(
                padding: const EdgeInsets.all(20),
                decoration: BoxDecoration(
                  color: Colors.white,
                  borderRadius: BorderRadius.circular(16),
                  boxShadow: [BoxShadow(color: Colors.black.withOpacity(0.06), blurRadius: 12)],
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    SegmentedButton<bool>(
                      segments: const [
                        ButtonSegment(value: true, label: const Text('Masuk')),
                        ButtonSegment(value: false, label: const Text('Daftar')),
                      ],
                      selected: {_login},
                      onSelectionChanged: (s) => setState(() => _login = s.first),
                    ),
                    const SizedBox(height: 16),
                    if (!_login) ...[
                      const Text('Nama lengkap', style: TextStyle(fontWeight: FontWeight.w600)),
                      const SizedBox(height: 6),
                      TextField(controller: _name, decoration: const InputDecoration(border: OutlineInputBorder())),
                      const SizedBox(height: 8),
                    ],
                    const Text('Email', style: TextStyle(fontWeight: FontWeight.w600)),
                    const SizedBox(height: 6),
                    TextField(
                      controller: _email,
                      keyboardType: TextInputType.emailAddress,
                      decoration: const InputDecoration(border: OutlineInputBorder()),
                    ),
                    const SizedBox(height: 8),
                    const Text('Kata sandi', style: TextStyle(fontWeight: FontWeight.w600)),
                    const SizedBox(height: 6),
                    TextField(
                      controller: _password,
                      obscureText: true,
                      decoration: const InputDecoration(border: OutlineInputBorder()),
                    ),
                    if (_error != null) ...[
                      const SizedBox(height: 12),
                      Text(_error!, style: const TextStyle(color: Colors.red, fontWeight: FontWeight.w600)),
                    ],
                    const SizedBox(height: 16),
                    ElevatedButton(
                      onPressed: _busy ? null : _submit,
                      child: Text(_busy ? 'Memproses…' : (_login ? 'Masuk' : 'Daftar')),
                    ),
                    const SizedBox(height: 10),
                    const Text('Versi MVP: akun orang tua/wali. Profil anak dikelola orang tua.',
                        style: TextStyle(fontSize: 12, color: Colors.grey)),
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _Hero extends StatelessWidget {
  const _Hero({super.key});

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(28),
      decoration: BoxDecoration(
        gradient: const LinearGradient(begin: Alignment.topLeft, end: Alignment.bottomRight,
            colors: [Color(0xFF2F5BEA), Color(0xFF6A8BFF)]),
        borderRadius: BorderRadius.circular(16),
      ),
      child: const Column(
        children: [
          Text('Generasi Emas Indonesia', style: TextStyle(color: Colors.white, fontSize: 26, fontWeight: FontWeight.bold)),
          SizedBox(height: 8),
          Text('Ekosistem pendidikan keluarga: pengasuhan, perkembangan anak, dan konsultasi AI yang bertanggung jawab.',
              style: TextStyle(color: Colors.white87)),
        ],
      ),
    );
  }
}
