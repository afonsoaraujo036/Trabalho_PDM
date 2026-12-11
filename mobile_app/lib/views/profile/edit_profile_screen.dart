import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../models/recipe.dart';
import '../../services/backend.dart';
import '../../viewmodels/auth_viewmodel.dart';
import '../common/widgets.dart';

class EditProfileScreen extends StatefulWidget {
  const EditProfileScreen({super.key});

  @override
  State<EditProfileScreen> createState() => _EditProfileScreenState();
}

class _EditProfileScreenState extends State<EditProfileScreen> {
  late final TextEditingController _description;

  /// Interesses escolhidos: slugs de categorias (o «Para ti» compara com slug e nome).
  late final Set<String> _selected = {};
  List<Category> _categories = [];
  bool _loadingCategories = true;
  bool _saving = false;

  @override
  void initState() {
    super.initState();
    final me = context.read<AuthViewModel>().me!;
    _description = TextEditingController(text: me.description);
    _loadCategories(me.interests);
  }

  Future<void> _loadCategories(List<String> interests) async {
    List<Category> cats = const [];
    try {
      cats = await context.read<RecipeApi>().categories();
    } catch (_) {
      // Sem categorias, mantém-se a edição da descrição apenas.
    }
    if (!mounted) return;
    setState(() {
      _categories = cats;
      // Interesses gravados podem ser nomes ou slugs; aceita ambos.
      final wanted = interests.map((e) => e.toLowerCase()).toSet();
      for (final c in cats) {
        if (wanted.contains(c.slug.toLowerCase()) ||
            wanted.contains(c.name.toLowerCase())) {
          _selected.add(c.slug);
        }
      }
      _loadingCategories = false;
    });
  }

  @override
  void dispose() {
    _description.dispose();
    super.dispose();
  }

  Future<void> _save() async {
    setState(() => _saving = true);
    final interests = [
      for (final c in _categories)
        if (_selected.contains(c.slug)) c.name,
    ];
    final error = await context.read<AuthViewModel>().updateProfile(
        description: _description.text.trim(), interests: interests);
    if (!mounted) return;
    setState(() => _saving = false);
    if (error != null) {
      showSnack(context, error);
    } else {
      Navigator.of(context).pop(true);
    }
  }

  @override
  Widget build(BuildContext context) => Scaffold(
        appBar: AppBar(
          title: const Text('Editar perfil'),
          actions: [
            TextButton(
                onPressed: _saving ? null : _save, child: const Text('Guardar'))
          ],
        ),
        body: ListView(
          padding: const EdgeInsets.all(16),
          children: [
            TextField(
              controller: _description,
              maxLines: 4,
              maxLength: 500,
              decoration: const InputDecoration(labelText: 'Sobre mim'),
            ),
            const SizedBox(height: 16),
            const SectionTitle('Interesses'),
            const Text(
              'Escolhe as categorias que te interessam — o feed «Para ti» dá-lhes prioridade.',
              style: TextStyle(fontSize: 13, color: Colors.grey),
            ),
            const SizedBox(height: 8),
            if (_loadingCategories)
              const Padding(
                padding: EdgeInsets.all(16),
                child: Center(child: CircularProgressIndicator()),
              )
            else if (_categories.isEmpty)
              const Text('Não foi possível carregar as categorias.')
            else
              Wrap(
                spacing: 8,
                runSpacing: 4,
                children: [
                  for (final c in _categories)
                    FilterChip(
                      label: Text(c.name),
                      selected: _selected.contains(c.slug),
                      onSelected: (on) => setState(() =>
                          on ? _selected.add(c.slug) : _selected.remove(c.slug)),
                    ),
                ],
              ),
          ],
        ),
      );
}
