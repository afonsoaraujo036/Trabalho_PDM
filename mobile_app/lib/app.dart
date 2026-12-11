import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import 'core/api_client.dart';
import 'core/config.dart';
import 'core/token_storage.dart';
import 'services/backend.dart';
import 'viewmodels/auth_viewmodel.dart';
import 'viewmodels/notifications_viewmodel.dart';
import 'views/auth/login_screen.dart';
import 'views/home_shell.dart';

/// Objetos partilhados por toda a app (um cliente HTTP, quatro APIs, estado de sessão).
class AppDependencies {
  AppDependencies(this.config)
      : client = ApiClient(),
        storage = TokenStorage() {
    users = UsersApi(client, config);
    recipes = RecipeApi(client, config);
    interactions = InteractionApi(client, config);
    activity = ActivityApi(client, config);
    auth = AuthViewModel(client, users, storage)..init();
  }

  final ApiConfig config;
  final ApiClient client;
  final TokenStorage storage;
  late final UsersApi users;
  late final RecipeApi recipes;
  late final InteractionApi interactions;
  late final ActivityApi activity;
  late final AuthViewModel auth;
}

class TastelumeApp extends StatelessWidget {
  const TastelumeApp({super.key, required this.deps});

  final AppDependencies deps;

  @override
  Widget build(BuildContext context) {
    return MultiProvider(
      providers: [
        ChangeNotifierProvider<ApiConfig>.value(value: deps.config),
        Provider<UsersApi>.value(value: deps.users),
        Provider<RecipeApi>.value(value: deps.recipes),
        Provider<InteractionApi>.value(value: deps.interactions),
        Provider<ActivityApi>.value(value: deps.activity),
        ChangeNotifierProvider<AuthViewModel>.value(value: deps.auth),
      ],
      child: MaterialApp(
        title: 'Tastelume',
        debugShowCheckedModeBanner: false,
        theme: _theme(),
        home: const AuthGate(),
      ),
    );
  }
}

/// Tema global da app: paleta quente "food", cards e campos arredondados.
ThemeData _theme() {
  final scheme = ColorScheme.fromSeed(
    seedColor: const Color(0xFFC64A1E), // terracota
    primary: const Color(0xFFC64A1E),
    secondary: const Color(0xFF2F6B4F), // verde-erva
    tertiary: const Color(0xFFB8860B), // mostarda
    surface: const Color(0xFFFFFDF9),
  );
  return ThemeData(
    useMaterial3: true,
    colorScheme: scheme,
    scaffoldBackgroundColor: const Color(0xFFFAF5EE),
    appBarTheme: AppBarTheme(
      centerTitle: false,
      backgroundColor: const Color(0xFFFAF5EE),
      titleTextStyle: TextStyle(
        color: scheme.onSurface,
        fontSize: 22,
        fontWeight: FontWeight.w800,
        letterSpacing: -0.3,
      ),
    ),
    cardTheme: CardThemeData(
      elevation: 1.5,
      shadowColor: Colors.brown.withValues(alpha: 0.15),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
    ),
    chipTheme: ChipThemeData(
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(20)),
      side: BorderSide(color: scheme.outlineVariant),
      selectedColor: scheme.primary.withValues(alpha: 0.16),
      checkmarkColor: scheme.primary,
      labelStyle: TextStyle(color: scheme.onSurface),
    ),
    inputDecorationTheme: InputDecorationTheme(
      filled: true,
      fillColor: Colors.white,
      border: OutlineInputBorder(
        borderRadius: BorderRadius.circular(14),
        borderSide: BorderSide(color: scheme.outlineVariant),
      ),
      enabledBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(14),
        borderSide: BorderSide(color: scheme.outlineVariant),
      ),
    ),
    filledButtonTheme: FilledButtonThemeData(
      style: FilledButton.styleFrom(
        minimumSize: const Size(0, 48),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
      ),
    ),
    snackBarTheme: const SnackBarThemeData(
      behavior: SnackBarBehavior.floating,
      shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.all(Radius.circular(12))),
    ),
  );
}

/// Decide o ecrã inicial consoante a sessão.
class AuthGate extends StatelessWidget {
  const AuthGate({super.key});

  @override
  Widget build(BuildContext context) {
    final auth = context.watch<AuthViewModel>();
    switch (auth.status) {
      case AuthStatus.unknown:
        return const Scaffold(body: Center(child: CircularProgressIndicator()));
      case AuthStatus.offline:
        return const OfflineScreen();
      case AuthStatus.loggedOut:
        // Se a sessão terminou com ecrãs abertos por cima (token expirado), fecha-os.
        WidgetsBinding.instance.addPostFrameCallback((_) {
          if (context.mounted)
            Navigator.of(context).popUntil((route) => route.isFirst);
        });
        return const LoginScreen();
      case AuthStatus.guest:
        return const HomeShell(key: ValueKey('guest'));
      case AuthStatus.loggedIn:
        return ChangeNotifierProvider<NotificationsViewModel>(
          key: ValueKey(auth.me!.id),
          create: (c) =>
              NotificationsViewModel(c.read<ActivityApi>())..startPolling(),
          child: const HomeShell(),
        );
    }
  }
}
