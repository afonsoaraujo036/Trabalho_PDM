import 'dart:async';

import 'package:flutter_test/flutter_test.dart';
import 'package:tastelume/core/api_client.dart';
import 'package:tastelume/core/config.dart';
import 'package:tastelume/models/interaction.dart';
import 'package:tastelume/models/recipe.dart';
import 'package:tastelume/models/user.dart';
import 'package:tastelume/services/backend.dart';
import 'package:tastelume/viewmodels/favorites_viewmodel.dart';
import 'package:tastelume/viewmodels/search_viewmodel.dart';

class PaginatedUsersApi extends UsersApi {
  PaginatedUsersApi() : super(ApiClient(), ApiConfig());

  final offsets = <int>[];
  Future<List<UserProfile>> Function(String, int)? handler;

  @override
  Future<List<UserProfile>> search(String q, {int offset = 0}) async {
    offsets.add(offset);
    return handler!(q, offset);
  }
}

class BatchRecipeApi extends RecipeApi {
  BatchRecipeApi() : super(ApiClient(), ApiConfig());

  final batches = <List<int>>[];
  final missing = <int>{};
  int? failAt;

  @override
  Future<PagedResult<Recipe>> list({
    String q = '',
    String ingredient = '',
    String? category,
    String? difficulty,
    String sort = 'popular',
    bool personalized = false,
    List<int>? ids,
    int limit = 20,
    int offset = 0,
  }) async {
    final requested = ids ?? const <int>[];
    batches.add(List.of(requested));
    if (batches.length == failAt) throw ApiException.network();
    final items = requested.reversed.where((id) => !missing.contains(id)).map((id) => Recipe(
      id: id,
      title: 'Receita $id',
      authorId: 1,
      category: const Category(slug: 'sopas', name: 'Sopas'),
      difficulty: 'facil',
      preparationTime: 30,
      createdAt: DateTime.utc(2026),
    )).toList();
    return PagedResult(items, items.length);
  }
}

List<UserProfile> users(int start, int count) => List.generate(count, (i) => UserProfile(
  id: start + i,
  username: 'user${start + i}',
  createdAt: DateTime.utc(2026),
));

void main() {
  test('pesquisa carrega além de 20, ignora duplicados e termina na página curta', () async {
    final api = PaginatedUsersApi()
      ..handler = (_, offset) async => offset == 0 ? users(1, 20) : users(20, 3);
    final vm = SearchViewModel(BatchRecipeApi(), api)..mode = SearchMode.users;
    addTearDown(vm.dispose);
    await vm.search('user');
    expect(vm.hasMoreUsers, isTrue);
    await vm.loadMore();
    expect(api.offsets, [0, 20]);
    expect(vm.userResults.map((u) => u.id), List.generate(22, (i) => i + 1));
    expect(vm.hasMoreUsers, isFalse);
    await vm.loadMore();
    expect(api.offsets.length, 2);
  });

  test('página adicional falhada mantém resultados e permite repetir o offset', () async {
    var fail = true;
    final api = PaginatedUsersApi()..handler = (_, offset) async {
      if (offset == 0) return users(1, 20);
      if (fail) throw ApiException.network();
      return users(21, 1);
    };
    final vm = SearchViewModel(BatchRecipeApi(), api)..mode = SearchMode.users;
    addTearDown(vm.dispose);
    await vm.search('user');
    await vm.loadMore();
    expect(vm.userResults.length, 20);
    expect(vm.loadMoreError, isNotNull);
    expect(vm.loadingMore, isFalse);
    fail = false;
    await vm.loadMore();
    expect(api.offsets, [0, 20, 20]);
    expect(vm.userResults.length, 21);
    expect(vm.loadMoreError, isNull);
  });

  test('resposta atrasada não mistura pesquisas nem bloqueia nova paginação', () async {
    final pending = Completer<List<UserProfile>>();
    final api = PaginatedUsersApi()..handler = (q, offset) async {
      if (q == 'antiga' && offset > 0) return pending.future;
      return q == 'antiga' ? users(1, 20) : users(100, 1);
    };
    final vm = SearchViewModel(BatchRecipeApi(), api)..mode = SearchMode.users;
    addTearDown(vm.dispose);
    await vm.search('antiga');
    final oldRequest = vm.loadMore();
    await vm.search('nova');
    pending.complete(users(21, 20));
    await oldRequest;
    expect(vm.userResults.single.id, 100);
    expect(vm.loadingMore, isFalse);
    expect(vm.hasMoreUsers, isFalse);
    await vm.search('');
    expect(vm.userResults, isEmpty);
    expect(vm.hasMoreUsers, isFalse);
  });

  test('página exata de 20 termina após resposta vazia', () async {
    final api = PaginatedUsersApi()
      ..handler = (_, offset) async => offset == 0 ? users(1, 20) : [];
    final vm = SearchViewModel(BatchRecipeApi(), api)..mode = SearchMode.users;
    addTearDown(vm.dispose);
    await vm.search('user');
    await vm.loadMore();
    expect(vm.userResults.length, 20);
    expect(vm.hasMoreUsers, isFalse);
  });

  for (final size in [0, 50, 51, 101]) {
    test('favoritos com $size receitas respeitam blocos e ordem', () async {
      final api = BatchRecipeApi();
      final ids = List.generate(size, (i) => size - i);
      final vm = CollectionViewModel(
        Collection(id: 1, name: 'Favoritos', recipeIds: ids),
        api,
        InteractionApi(ApiClient(), ApiConfig()),
      );
      addTearDown(vm.dispose);
      await vm.load();
      expect(vm.error, isNull);
      expect(vm.recipes.map((r) => r.id), ids);
      expect(api.batches.length, (size / 50).ceil());
      expect(api.batches.every((batch) => batch.length <= 50), isTrue);
    });
  }

  test('receita apagada num bloco não impede carregar blocos seguintes', () async {
    final api = BatchRecipeApi()..missing.add(1);
    final vm = CollectionViewModel(
      Collection(id: 1, name: 'Favoritos', recipeIds: List.generate(51, (i) => i + 1)),
      api,
      InteractionApi(ApiClient(), ApiConfig()),
    );
    addTearDown(vm.dispose);
    await vm.load();
    expect(vm.recipes.map((r) => r.id), List.generate(50, (i) => i + 2));
  });

  test('falha num bloco mostra erro e permite recarregar a lista completa', () async {
    final api = BatchRecipeApi()..failAt = 2;
    final vm = CollectionViewModel(
      Collection(id: 1, name: 'Favoritos', recipeIds: List.generate(51, (i) => i + 1)),
      api,
      InteractionApi(ApiClient(), ApiConfig()),
    );
    addTearDown(vm.dispose);
    await vm.load();
    expect(vm.error, isNotNull);
    expect(vm.loading, isFalse);
    api.failAt = null;
    await vm.load();
    expect(vm.error, isNull);
    expect(vm.recipes.length, 51);
  });
}
