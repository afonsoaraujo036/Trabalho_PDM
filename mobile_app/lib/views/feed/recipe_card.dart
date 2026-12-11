import 'package:flutter/material.dart';

import '../../core/format.dart';
import '../../models/recipe.dart';
import '../common/widgets.dart';
import '../navigation.dart';

class RecipeCard extends StatelessWidget {
  const RecipeCard({super.key, required this.recipe});

  final Recipe recipe;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final muted = theme.textTheme.bodySmall
        ?.copyWith(color: Colors.grey.shade700);
    return Card(
      clipBehavior: Clip.antiAlias,
      margin: const EdgeInsets.symmetric(horizontal: 12, vertical: 7),
      child: InkWell(
        onTap: () => openRecipe(context, recipe.id),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Stack(
              children: [
                RecipeImage(imageUrl: recipe.imageUrl, height: 180),
                Positioned(
                  top: 10,
                  left: 10,
                  child: _Badge(
                    color: theme.colorScheme.secondary,
                    child: Text(recipe.category.name,
                        style: const TextStyle(
                            color: Colors.white,
                            fontSize: 12,
                            fontWeight: FontWeight.w600)),
                  ),
                ),
                if (recipe.ratingAvg != null)
                  Positioned(
                    top: 10,
                    right: 10,
                    child: _Badge(
                      color: Colors.black54,
                      child: Row(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          Icon(Icons.star,
                              size: 14, color: Colors.amber.shade400),
                          const SizedBox(width: 3),
                          Text(formatRating(recipe.ratingAvg),
                              style: const TextStyle(
                                  color: Colors.white,
                                  fontSize: 12,
                                  fontWeight: FontWeight.w600)),
                        ],
                      ),
                    ),
                  ),
              ],
            ),
            Padding(
              padding: const EdgeInsets.all(12),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(recipe.title,
                      style: theme.textTheme.titleMedium
                          ?.copyWith(fontWeight: FontWeight.bold)),
                  const SizedBox(height: 4),
                  Text(
                    '${formatMinutes(recipe.preparationTime)} · ${difficultyLabel(recipe.difficulty)}',
                    style: muted,
                  ),
                  const SizedBox(height: 8),
                  Row(
                    children: [
                      Avatar(name: recipe.authorLabel, radius: 10),
                      const SizedBox(width: 6),
                      Expanded(
                        child: Text(recipe.authorLabel,
                            style: muted, overflow: TextOverflow.ellipsis),
                      ),
                      _Count(icon: Icons.favorite, count: recipe.likeCount,
                          color: Colors.redAccent, muted: muted),
                      _Count(icon: Icons.chat_bubble_outline,
                          count: recipe.commentCount,
                          color: Colors.grey, muted: muted),
                      _Count(icon: Icons.visibility_outlined,
                          count: recipe.viewCount,
                          color: Colors.grey, muted: muted),
                    ],
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _Badge extends StatelessWidget {
  const _Badge({required this.color, required this.child});

  final Color color;
  final Widget child;

  @override
  Widget build(BuildContext context) => Container(
        padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 5),
        decoration: BoxDecoration(
          color: color.withValues(alpha: 0.92),
          borderRadius: BorderRadius.circular(20),
        ),
        child: child,
      );
}

class _Count extends StatelessWidget {
  const _Count(
      {required this.icon,
      required this.count,
      required this.color,
      required this.muted});

  final IconData icon;
  final int count;
  final Color color;
  final TextStyle? muted;

  @override
  Widget build(BuildContext context) => Padding(
        padding: const EdgeInsets.only(left: 12),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(icon, size: 15, color: color),
            Text(' $count', style: muted),
          ],
        ),
      );
}
