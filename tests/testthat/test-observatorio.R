test_that("el corte conserva rutas y metadatos", {
  for (f in c("INEGI", "Banxico")) {
    x <- catalogo_seriesmx(f)
    k <- if (f == "INEGI") x$clave_bie else x$clave_sie
    expect_equal(nrow(x), if (f == "INEGI") 89782 else 140527)
    expect_equal(length(unique(k)), if (f == "INEGI") 89535 else 131512)
    expect_equal(sum(is.na(x$unidad)), if (f == "INEGI") 0 else 6)
    expect_false(anyNA(x$estado_metadatos))
  }
})
test_that("las fichas se consultan sin token", {
  x <- catalogo_seriesmx("INEGI", "736183", "pib total desestacionalizado")
  expect_true("Variación Porcentual" %in% x$unidad)
  expect_true("Pesos por Dólar" %in% catalogo_seriesmx("Banxico", "sf17908")$unidad)
  expect_equal(nrow(catalogo_seriesmx("Banxico", "SINCLAVE")), 0L)
})
