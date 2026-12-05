import 'package:flutter/material.dart';
import 'api.dart';
import 'screens/login_screen.dart';
import 'screens/home_screen.dart';

void main() {
  runApp(const GeiApp());
}

class GeiApp extends StatelessWidget {
  const GeiApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Generasi Emas Indonesia',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        useMaterial3: true,
        colorSchemeSeed: const Color(0xFF2F5BEA),
        scaffoldBackgroundColor: const Color(0xFFF6F7FB),
      ),
      home: const _Root(),
    );
  }
}

class _Root extends StatefulWidget {
  const _Root({super.key});

  @override
  State<_Root> createState() => _RootState();
}

class _RootState extends State<_Root> {
  bool _loggedIn = false;

  @override
  void initState() {
    super.initState();
    _check();
  }

  Future<void> _check() async {
    final logged = await api.checkLoggedIn();
    setState(() => _loggedIn = logged);
  }

  @override
  Widget build(BuildContext context) {
    return _loggedIn ? const HomeScreen() : const LoginScreen();
  }
}
