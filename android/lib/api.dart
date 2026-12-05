import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

/// Lightweight API client for the GEI FastAPI backend.
/// Points at the same API the web app uses (set the base URL per build).
class ApiClient {
  static const String baseUrl = String.fromEnvironment(
    'GEI_API_BASE',
    defaultValue: 'http://10.0.2.2:8000', // Android emulator -> host backend
  );

  String? _token;

  Future<void> _loadToken() async {
    final prefs = await SharedPreferences.getInstance();
    _token = prefs.getString('gei_token');
  }

  Future<void> setToken(String? token) async {
    _token = token;
    final prefs = await SharedPreferences.getInstance();
    if (token == null) {
      await prefs.remove('gei_token');
    } else {
      await prefs.setString('gei_token', token);
    }
  }

  bool get isLoggedIn => _token != null && _token!.isNotEmpty;

  /// Loads the persisted token and reports whether a session exists.
  Future<bool> checkLoggedIn() async {
    await _loadToken();
    return isLoggedIn;
  }

  /// Performs an HTTP call and returns the decoded JSON (Map or List).
  Future<dynamic> _call(
    String path, {
    String method = 'GET',
    Map<String, dynamic>? body,
    bool auth = true,
  }) async {
    await _loadToken();
    final headers = {'Content-Type': 'application/json'};
    if (auth && _token != null) {
      headers['Authorization'] = 'Bearer $_token';
    }
    final res = await http.post(
      Uri.parse('$baseUrl$path'),
      headers: headers,
      body: body == null ? null : jsonEncode(body),
    );
    final text = res.body;
    if (res.statusCode >= 200 && res.statusCode < 300) {
      return jsonDecode(text);
    }
    throw ApiException(_detail(text) ?? 'Request failed (${res.statusCode})');
  }

  String? _detail(String text) {
    try {
      final data = jsonDecode(text);
      if (data is Map && data.containsKey('detail')) {
        return data['detail'] as String;
      }
    } catch (_) {}
    return null;
  }

  // ---- auth ----
  Future<Map<String, dynamic>> login(String email, String password) async {
    final data = await _call('/auth/login', method: 'POST', body: {'email': email, 'password': password}, auth: false);
    return data as Map<String, dynamic>;
  }

  Future<Map<String, dynamic>> register(String email, String name, String password) async {
    final data = await _call('/auth/register', method: 'POST', body: {'email': email, 'full_name': name, 'password': password}, auth: false);
    return data as Map<String, dynamic>;
  }

  // ---- families / children ----
  Future<List<Map<String, dynamic>>> families() async {
    final data = await _call('/families');
    return _asList(data);
  }

  Future<List<Map<String, dynamic>>> children() async {
    final data = await _call('/children');
    return _asList(data);
  }

  Future<Map<String, dynamic>> createFamily(String name) async {
    final data = await _call('/families', method: 'POST', body: {'name': name});
    return data as Map<String, dynamic>;
  }

  Future<Map<String, dynamic>> createChild(String familyId, String name, String birthDate) async {
    final data = await _call('/children', method: 'POST', body: {'family_id': familyId, 'name': name, 'birth_date': birthDate});
    return data as Map<String, dynamic>;
  }

  // ---- academy ----
  Future<List<Map<String, dynamic>>> contents(String? ageGroup) async {
    final path = '/academy/contents' + (ageGroup != null && ageGroup.isNotEmpty ? '?age_group=$ageGroup' : '');
    final data = await _call(path);
    return _asList(data);
  }

  // ---- consultation ----
  Future<Map<String, dynamic>> consult(String question, String? childId) async {
    final data = await _call('/consultations', method: 'POST', body: {'question': question, 'child_id': childId});
    return data as Map<String, dynamic>;
  }

  // ---- consents / privacy ----
  Future<List<Map<String, dynamic>>> consents() async {
    final data = await _call('/consents');
    return _asList(data);
  }

  Future<Map<String, dynamic>> privacyAction(String action) async {
    final data = await _call('/privacy/action', method: 'POST', body: {'action': action});
    return data as Map<String, dynamic>;
  }

  List<Map<String, dynamic>> _asList(dynamic data) {
    if (data is List) {
      return data.cast<Map<String, dynamic>>().toList();
    }
    return [];
  }
}

class ApiException implements Exception {
  final String message;
  ApiException(this.message);
  @override
  String toString() => 'ApiException: $message';
}

final ApiClient api = ApiClient();
